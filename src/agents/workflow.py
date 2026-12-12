
from pathlib import Path
from typing import TypedDict, Any

from src.document_processing.document_processor import process_document
from src.reconciliation.exception_detector import detect_all_exceptions
from src.rag.rag_chain import generate_policy_answer

from langgraph.graph import StateGraph, START, END


class InvestigationState(TypedDict, total=False):
    # Input document paths
    purchase_order_path: str
    goods_receipt_path: str
    invoice_path: str

    # Results returned by document processing
    processed_documents: dict[str, Any]

    # Extracted and validated financial records
    purchase_order: dict[str, Any] | None
    goods_receipt: dict[str, Any] | None
    invoice: dict[str, Any] | None

    # Detected exceptions
    exceptions: list[dict[str, Any]]

    # RAG and LLM results
    policy_answer: str
    retrieved_evidence: list[dict[str, Any]]

    # Final investigation output
    final_report: dict[str, Any]

    # Processing errors
    errors: list[str]


# --------------------------------------------------
# NODE 1: PROCESS DOCUMENTS
# --------------------------------------------------

def process_documents(state: InvestigationState) -> dict:
    """
    Process PO, GRN, and invoice documents.

    Resolve relative paths and extract the first valid
    record from each document.
    """

    document_paths = {
        "purchase_order": state.get("purchase_order_path"),
        "goods_receipt": state.get("goods_receipt_path"),
        "invoice": state.get("invoice_path"),
    }

    processed_documents = {}
    extracted_records = {}
    errors = []

    # Project root: financial-document-audit-agent/
    project_root = Path(__file__).resolve().parents[2]

    for document_type, file_path in document_paths.items():

        if not file_path:
            processed_documents[document_type] = None
            extracted_records[document_type] = None
            continue

        try:
            supplied_path = Path(file_path).expanduser()

            if supplied_path.is_absolute():
                resolved_path = supplied_path.resolve()
            else:
                # First check the current working directory.
                cwd_path = supplied_path.resolve()

                # Then check relative to the project root.
                project_path = (project_root / supplied_path).resolve()

                if cwd_path.is_file():
                    resolved_path = cwd_path
                else:
                    resolved_path = project_path

            # Verify that the document exists.
            if not resolved_path.is_file():
                raise FileNotFoundError(
                    f"Document not found. "
                    f"Provided path: {file_path}. "
                    f"Checked path: {resolved_path}"
                )

            # Process the document.
            result = process_document(str(resolved_path))

            processed_documents[document_type] = result

            records = result.get("records", [])

            if not records:
                extracted_records[document_type] = None

                errors.append(
                    f"No records extracted from {document_type}."
                )
                continue

            first_record = records[0]

            if first_record.get("status") != "passed":
                extracted_records[document_type] = None

                errors.append(
                    f"{document_type} contains invalid data "
                    "or a financial validation exception."
                )
                continue

            extracted_records[document_type] = (
                first_record["financial_record"]
            )

        except Exception as exc:
            processed_documents[document_type] = None
            extracted_records[document_type] = None

            errors.append(
                f"Failed to process {document_type}: {str(exc)}"
            )

    return {
        "processed_documents": processed_documents,
        "purchase_order": extracted_records["purchase_order"],
        "goods_receipt": extracted_records["goods_receipt"],
        "invoice": extracted_records["invoice"],
        "errors": errors,
    }


# --------------------------------------------------
# NODE 2: DETECT EXCEPTIONS
# --------------------------------------------------

def detect_exceptions(state: InvestigationState) -> dict:
    """
    Detect financial exceptions and document-processing
    validation failures.
    """

    purchase_order = state.get("purchase_order")
    goods_receipt = state.get("goods_receipt")
    invoice = state.get("invoice")

    exceptions = detect_all_exceptions(
        purchase_order,
        goods_receipt,
        invoice,
    )

    document_paths = {
        "purchase_order": state.get("purchase_order_path"),
        "goods_receipt": state.get("goods_receipt_path"),
        "invoice": state.get("invoice_path"),
    }

    processed_documents = state.get("processed_documents", {})

    # Distinguish missing documents from processing failures.
    for exception in exceptions:

        if exception.get("exception_type") != "MISSING_DOCUMENT":
            continue

        document_type = exception.get("document")

        if document_paths.get(document_type):

            result = processed_documents.get(document_type)

            if result is None:
                exception["exception_type"] = (
                    "DOCUMENT_PROCESSING_FAILED"
                )

                exception["message"] = (
                    f"{document_type} was uploaded but "
                    "could not be processed."
                )

            else:
                exception["exception_type"] = (
                    "INVALID_DOCUMENT_DATA"
                )

                exception["message"] = (
                    f"{document_type} was uploaded, but no valid "
                    "record could be extracted."
                )

    # Include arithmetic validation failures.
    for document_type, result in processed_documents.items():

        if not result:
            continue

        for record in result.get("records", []):

            if record.get("status") != "financial_exception":
                continue

            validation = record.get("validation", {})

            exceptions.append({
                "exception_type": "FINANCIAL_TOTAL_MISMATCH",
                "document": document_type,
                "document_number": record.get("document_number"),
                "expected_total": validation.get("expected_total"),
                "actual_total": validation.get("actual_total"),
                "difference": validation.get("difference"),
                "message": (
                    f"Financial total mismatch detected "
                    f"in {document_type}."
                ),
            })

    return {
        "exceptions": exceptions
    }


# --------------------------------------------------
# NODE 3: GENERATE POLICY EXPLANATION USING RAG
# --------------------------------------------------

def generate_policy_explanation(
    state: InvestigationState
) -> dict:
    """
    Generate a policy-based explanation only when
    the required documents have been processed successfully.
    """

    exceptions = state.get("exceptions", [])

    if not exceptions:
        return {
            "policy_answer": "",
            "retrieved_evidence": [],
        }

    # Document failures must not be interpreted as
    # confirmed financial discrepancies.
    processing_failure_types = {
        "DOCUMENT_PROCESSING_FAILED",
        "INVALID_DOCUMENT_DATA",
        "MISSING_DOCUMENT",
    }

    has_processing_failure = (
        bool(state.get("errors"))
        or any(
            exception.get("exception_type")
            in processing_failure_types
            for exception in exceptions
        )
    )

    if has_processing_failure:
        return {
            "policy_answer": (
                "Policy explanation was not generated because "
                "one or more documents could not be processed "
                "or validated. Resolve the document-processing "
                "issues before investigating financial discrepancies."
            ),
            "retrieved_evidence": [],
        }

    # Build a question from detected exceptions.
    exception_details = "\n".join(
        f"- {exception.get('message', 'Exception detected.')}"
        for exception in exceptions
    )

    policy_query = f"""
    The following financial document exceptions were detected:

    {exception_details}

    Based on the company's financial policies:

    1. Explain how these exceptions should be handled.
    2. Identify the responsibilities of the relevant teams.
    3. Explain supplier resolution options, if specified.
    4. State the payment approval conditions.
    5. If the policy does not address an exception,
       clearly state that it is not specified.

    Use only the retrieved policy evidence.
    Do not perform financial calculations.
    Do not invent policy rules.
    """

    try:
        # Retrieve policy evidence and generate explanation.
        result = generate_policy_answer(policy_query)

        # Convert LangChain Document objects into dictionaries.
        retrieved_evidence = [
            {
                "content": document.page_content,
                "source": document.metadata.get(
                    "source", "Unknown"
                ),
                "policy_type": document.metadata.get(
                    "policy_type", "Unknown"
                ),
            }
            for document in result["retrieved_documents"]
        ]

        return {
            "policy_answer": result["answer"],
            "retrieved_evidence": retrieved_evidence,
        }

    except Exception as exc:
        return {
            "policy_answer": "",
            "retrieved_evidence": [],
            "errors": state.get("errors", []) + [
                f"Policy explanation failed: {str(exc)}"
            ],
        }


# --------------------------------------------------
# NODE 4: BUILD FINAL INVESTIGATION REPORT
# --------------------------------------------------

def build_investigation_report(
    state: InvestigationState
) -> dict:
    """
    Build a structured financial investigation report.
    """

    exceptions = state.get("exceptions", [])

    report = {
        "investigation_status": (
            "exceptions_detected"
            if exceptions
            else "no_exceptions_detected"
        ),

        "purchase_order": state.get("purchase_order"),

        "goods_receipt": state.get("goods_receipt"),

        "invoice": state.get("invoice"),

        "exceptions": exceptions,

        "policy_explanation": state.get(
            "policy_answer", ""
        ),

        "retrieved_evidence": state.get(
            "retrieved_evidence", []
        ),

        "errors": state.get("errors", []),

        "human_review_required": True,
    }

    return {
        "final_report": report
    }


# --------------------------------------------------
# CONDITIONAL ROUTING
# --------------------------------------------------

def route_after_exception_detection(
    state: InvestigationState
) -> str:
    """
    Decide whether policy explanation is required.
    """

    if state.get("exceptions"):
        return "generate_policy_explanation"

    return "build_investigation_report"


# --------------------------------------------------
# BUILD LANGGRAPH WORKFLOW
# --------------------------------------------------

def build_investigation_graph():
    """
    Create and compile the financial investigation workflow.
    """

    workflow = StateGraph(InvestigationState)

    # Register workflow nodes.
    workflow.add_node(
        "process_documents",
        process_documents
    )

    workflow.add_node(
        "detect_exceptions",
        detect_exceptions
    )

    workflow.add_node(
        "generate_policy_explanation",
        generate_policy_explanation
    )

    workflow.add_node(
        "build_investigation_report",
        build_investigation_report
    )

    # Connect initial nodes.
    workflow.add_edge(
        START,
        "process_documents"
    )

    workflow.add_edge(
        "process_documents",
        "detect_exceptions"
    )

    # Conditional routing.
    workflow.add_conditional_edges(
        "detect_exceptions",
        route_after_exception_detection,
        {
            "generate_policy_explanation":
                "generate_policy_explanation",

            "build_investigation_report":
                "build_investigation_report",
        }
    )

    # Complete the workflow.
    workflow.add_edge(
        "generate_policy_explanation",
        "build_investigation_report"
    )

    workflow.add_edge(
        "build_investigation_report",
        END
    )

    return workflow.compile()
