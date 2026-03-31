import os
import uuid
from langchain_docling import DoclingLoader
from langchain_docling.loader import ExportType
from docling_core.transforms.chunker import HierarchicalChunker
from langchain_community.document_loaders import CSVLoader
from src.apps.qdrant_service import insert_points

def get_chunk_documents(source: str, collections: list, roles: list) -> list[dict]:
    """ Returns a list of chunks """
    chunk_documents = DoclingLoader(
        file_path = source,
        export_type=ExportType.DOC_CHUNKS,
        chunker=HierarchicalChunker()
    )
    chunks = chunk_documents.load()
    chunk_data = get_formated_chunks(chunks, collections, roles)

    print("Generated chunked documents")
    return chunk_data

def get_formated_chunks(chunk_documents, collections, roles) -> list[dict]:
    """ Returns a list of formatted chunks """
    parts = []
    for i, chunk in enumerate(chunk_documents, 1):
        dl_meta  = chunk.metadata.get("dl_meta", {})
        headings = dl_meta.get("headings", [])
        doc_items = dl_meta.get("doc_items", [])
        doc_obj = doc_items[-1]
        chunk_type = doc_obj.get("label", None)
        prov_list = doc_obj.get("prov", None)
        page_number = None
        if prov_list and isinstance(prov_list, list) and len(prov_list) > 0:
            first_item = prov_list[0]
            if first_item and isinstance(first_item, dict):
                page_number = first_item.get('page_no', None)

        origin = dl_meta.get("origin", [])
        file_name = origin.get("filename", None)
        breadcrumb   = " > ".join(headings) if headings else "Unknown"
        chunk_text = f"{breadcrumb}\n{chunk.page_content}" if breadcrumb else chunk.page_content

        parts.append(
            {
                "parent_chunk_id": str(uuid.uuid4().hex),
                "collection": collections,
                "access_roles": roles,
                "source_document": file_name,
                "page_number": page_number,
                "chunk_type": chunk_type,
                "section_title": headings,
                "chunk_text": chunk_text,
                "chunk_content": chunk.page_content,
            }
        )
    print("Formatted chunked documents to dictionary object")
    return parts

def get_csv_formatted_chunked_data(source: str, collections, roles) -> list[dict]:
    """ Returns a list of formatted csv chunks """
    csvloader = CSVLoader(file_path=source)
    csvdocuments = csvloader.load()

    parts = []
    if csvdocuments:
        for document in csvdocuments:
            parts.append(
                {
                    "parent_chunk_id": str(uuid.uuid4().hex),
                    "collection": collections,
                    "access_roles": roles,
                    "source_document": os.path.basename(document.metadata['source']),
                    "page_number": document.metadata['row'],
                    "chunk_type": "row",
                    "section_title": [],
                    "chunk_text": document.page_content,
                    "chunk_content": document.page_content,
                }
            )
    return parts

def load_general():
    """" Loads general data """
    print("Initialized General data")
    collections: list = ["general"]
    roles: list = ["c_level","employee","engineering","finance","marketing"]

    folder = "D:/Workspace/AIEngineering/FinSolveTech/data/general"
    documents = ["employee_handbook.pdf"]

    for document in documents:
        doc_source = folder+"/"+document
        # Get chunk data
        chunk_data = get_chunk_documents(doc_source, collections, roles)

        # Insert
        response = insert_points(chunk_data, roles, collections)
        print(response)

    print("Data loading completed")

def load_hr():
    """" Loads hr data """
    print("Initialized HR data")
    collections: list = ["general"]
    roles: list = ["c_level","employee","engineering","finance","marketing"]

    folder = "D:/Workspace/AIEngineering/FinSolveTech/data/hr"
    documents = ["hr_data.csv"]

    for document in documents:
        doc_source = folder+"/"+document
        # Get chunk data
        chunk_data = get_csv_formatted_chunked_data(doc_source, collections, roles)
        # Insert
        response = insert_points(chunk_data)
        print(response)

    print("Data loading completed")

def load_engineering():
    """" Loads engineering data """
    print("Initialized Engineering data")
    collections: list = ["engineering"]
    roles: list = ["engineering","c_level"]

    folder = "D:/Workspace/AIEngineering/FinSolveTech/data/engineering"
    documents = ["engineering_master_doc.md","incident_report_log.md","sprint_metrics_2024.md","system_sla_report_2024.md"]

    for document in documents:
        doc_source = folder+"/"+document
        # Get chunk data
        chunk_data = get_chunk_documents(doc_source, collections, roles)
        # Insert
        response = insert_points(chunk_data, roles, collections)
        print(response)

    print("Data loading completed")

def load_finance():
    """" Loads finance data """
    print("Initialized Finance data")
    collections: list = ["finance"]
    roles: list = ["finance","c_level"]

    folder = "D:/Workspace/AIEngineering/FinSolveTech/data/finance"
    documents = ["department_budget_2024.docx","financial_summary.docx","quarterly_financial_report.docx","vendor_payments_summary.docx"]

    for document in documents:
        doc_source = folder+"/"+document
        # Get chunk data
        chunk_data = get_chunk_documents(doc_source, collections, roles)
        # Insert
        response = insert_points(chunk_data, roles, collections)
        print(response)

    print("Data loading completed")

def load_marketing():
    """" Loads marketing data """
    print("Initialized Marketing data")
    collections: list = ["marketing"]
    roles: list = ["marketing","c_level"]

    folder = "D:/Workspace/AIEngineering/FinSolveTech/data/marketing"
    documents = ["campaign_performance_data.docx","customer_acquisition_report.docx","marketing_report_2024.docx","marketing_report_q1_2024.docx", "marketing_report_q2_2024.docx", "marketing_report_q3_2024.docx", "marketing_report_q4_2024.docx"]

    for document in documents:
        doc_source = folder+"/"+document
        # Get chunk data
        chunk_data = get_chunk_documents(doc_source, collections, roles)
        # Insert
        response = insert_points(chunk_data, roles, collections)
        print(response)

    print("Data loading completed")

if __name__ == "__main__":

    """ One time load """
    print("Onetime data load")
    #load_general()
    #load_hr()
    #load_engineering()
    #load_finance()
    #load_marketing()
