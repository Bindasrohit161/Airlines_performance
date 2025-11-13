# -------------------------------------------------------------------------------- NOTEBOOK-CELL: CODE
# Required imports
from utils.notebookhelpers.helpers import Helpers
from simple_salesforce import Salesforce
import pandas as pd
import json

context = Helpers.getOrCreateContext(contextId='contextId', localVars=locals())

# -------------------------------------------------------------------------------- NOTEBOOK-CELL: CODE
# Get final prediction data (not used for this run, kept for flow consistency)
final_prediction = None

# Get email drafts data
try:
    email_drafts = Helpers.getEntityData(context, 'email_drafts')
    if email_drafts is None or email_drafts.empty:
        print("No email drafts found")
    else:
        print(f"Loaded {len(email_drafts)} email drafts")
except Exception as e:
    print(f"No email drafts found: {e}")
    email_drafts = pd.DataFrame()

# Define columns to save
columns_to_save = [
    'CaseNumber',
    'Status',
    'Message'
]

# -------------------------------------------------------------------------------- NOTEBOOK-CELL: CODE
# Process updates only if data exists
output_df_1 = None

if email_drafts is None or email_drafts.empty:
    print("No email drafts to process")
    output_df_1 = pd.DataFrame(columns=columns_to_save)
else:
    print(f"Processing {len(email_drafts)} cases...")
    triage_df = email_drafts[['CaseNumber', 'email_draft']].copy()

    # Connect to Salesforce
    username = 'au.ai'
    password = 'G!'
    security_token = 'FA'

    sf = Salesforce(
        username=username,
        password=password,
        security_token=security_token,
        domain='autofi.my'
    )

    results = []

    # Process each case
    for _, row in triage_df.iterrows():
        case_number = str(row['CaseNumber']).strip()
        print(f"Processing Case: {case_number}")

        if pd.isna(row['email_draft']) or not str(row['email_draft']).strip():
            message = "No email draft text available"
            print(f"✗ {message} for {case_number}")
            results.append({
                'CaseNumber': case_number,
                'Status': 'Skipped',
                'Message': message
            })
            continue

        # Find Case ID
        query = f"SELECT Id FROM Case WHERE CaseNumber = '{case_number.replace(\"'\", \"\\\\'\")}'"
        result = sf.query_all(query)

        if result['totalSize'] > 0:
            case_id = result['records'][0]['Id']

            # Post email draft to Chatter feed
            email_text = str(row['email_draft'])

            try:
                body = {
                    "body": {
                        "messageSegments": [
                            {
                                "type": "Text",
                                "text": email_text
                            }
                        ]
                    },
                    "feedElementType": "FeedItem",
                    "subjectId": case_id
                }

                sf.restful(
                    path='chatter/feed-elements/',
                    method='POST',
                    data=json.dumps(body)
                )
                print(f"✓ Posted email draft to Chatter for {case_number}")
                results.append({
                    'CaseNumber': case_number,
                    'Status': 'Posted',
                    'Message': 'Email draft posted to Chatter feed'
                })
            except Exception as e:
                error_message = f"Failed to post email draft: {e}"
                print(f"✗ {error_message} for {case_number}")
                results.append({
                    'CaseNumber': case_number,
                    'Status': 'Failed',
                    'Message': str(e)
                })
        else:
            message = "Case not found"
            print(f"✗ {message} for {case_number}")
            results.append({
                'CaseNumber': case_number,
                'Status': 'Failed',
                'Message': message
            })

    output_df_1 = pd.DataFrame(results, columns=columns_to_save) if results else pd.DataFrame(columns=columns_to_save)
    print(f"\nCompleted: {len(results)} cases processed")

# -------------------------------------------------------------------------------- NOTEBOOK-CELL: CODE
# Save output
Helpers.save_output_dataset(context=context, output_name='production_push', data_frame=output_df_1)

