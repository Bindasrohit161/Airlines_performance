from utils.notebookhelpers.helpers import Helpers
from simple_salesforce import Salesforce
import pandas as pd
import json


context = Helpers.getOrCreateContext(contextId='contextId', localVars=locals())


def _normalize_case_number(raw_case_number: object) -> str:
    if pd.isna(raw_case_number):
        return ""
    return str(raw_case_number).strip()


def _build_chatter_payload(case_id: str, email_text: str) -> str:
    body = {
        "body": {
            "messageSegments": [
                {
                    "type": "Text",
                    "text": email_text,
                }
            ]
        },
        "feedElementType": "FeedItem",
        "subjectId": case_id,
    }
    return json.dumps(body)


def push_email_drafts():
    output_columns = ["CaseNumber", "Status", "Message"]
    results = []

    try:
        email_drafts = Helpers.getEntityData(context, "email_drafts")
        if email_drafts is None or email_drafts.empty:
            print("No email drafts to process")
            return pd.DataFrame(columns=output_columns)

        email_drafts = email_drafts.copy()
        email_drafts = email_drafts.dropna(subset=["CaseNumber"])
        email_drafts = email_drafts.drop_duplicates(subset=["CaseNumber"])
        print(f"Processing {len(email_drafts)} email drafts...")
    except Exception as exc:
        print(f"Failed to load email drafts: {exc}")
        return pd.DataFrame(columns=output_columns)

    sf = Salesforce(
        username="au.ai",
        password="G!",
        security_token="FA",
        domain="autofi.my",
    )

    for _, row in email_drafts.iterrows():
        case_number = _normalize_case_number(row.get("CaseNumber"))
        email_text = row.get("email_draft")

        if not case_number:
            results.append(
                {"CaseNumber": case_number, "Status": "Skipped", "Message": "Missing case number"}
            )
            continue

        if not email_text or pd.isna(email_text):
            results.append(
                {"CaseNumber": case_number, "Status": "Skipped", "Message": "Missing email draft text"}
            )
            continue

        print(f"Posting email draft for Case {case_number}")

        try:
            escaped_case_number = case_number.replace("'", "\\'")
            query = f"SELECT Id FROM Case WHERE CaseNumber = '{escaped_case_number}'"
            query_result = sf.query_all(query)

            if query_result["totalSize"] == 0:
                message = "Case not found in Salesforce"
                print(f"✗ {message} for {case_number}")
                results.append({"CaseNumber": case_number, "Status": "Failed", "Message": message})
                continue

            case_id = query_result["records"][0]["Id"]
            payload = _build_chatter_payload(case_id, str(email_text))
            sf.restful(path="chatter/feed-elements", method="POST", data=payload)

            results.append({"CaseNumber": case_number, "Status": "Posted", "Message": "Draft posted to Chatter"})
            print(f"✓ Email draft posted for {case_number}")

        except Exception as exc:
            error_message = f"Failed to post email draft: {exc}"
            print(f"✗ {error_message}")
            results.append({"CaseNumber": case_number, "Status": "Failed", "Message": str(exc)})

    return pd.DataFrame(results, columns=output_columns)


def main():
    output_df = push_email_drafts()
    Helpers.save_output_dataset(context=context, output_name="production_push", data_frame=output_df)


if __name__ == "__main__":
    main()

