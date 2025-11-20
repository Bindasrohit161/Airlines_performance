"""
FIXED VERSION - Key changes:
1. Added normalize_case_number() function to handle format mismatches
2. Fixed the matching logic in process_account_async() to properly compare case numbers
3. Added better handling when LLM suggests a different target case
"""

# Add this function BEFORE process_account_async
def normalize_case_number(case_num):
    """Normalize case number by removing leading zeros and converting to string"""
    if pd.isna(case_num) or case_num == "" or case_num is None:
        return ""
    # Convert to string and strip
    case_str = str(case_num).strip()
    # If it's all digits, remove leading zeros
    if case_str.isdigit():
        return str(int(case_str))
    return case_str

# FIXED process_account_async function
async def process_account_async(account_id, g):
    print(f"Processing account_id: {account_id} ({len(g)} cases)")
    
    # Sort by CreatedDate (oldest first)
    g_sorted = g.sort_values('CreatedDate').reset_index(drop=True)
    rows = g_sorted.to_dict(orient='records')
    
    # Track parent relationships: child_case -> parent_case
    parent_map = {}
    account_suggestions = []
    
    # Create semaphore for rate limiting
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
    
    # Collect all comparison tasks
    tasks = []
    task_metadata = []
    
    for j in range(1, len(rows)):
        newer = rows[j]
        
        for i in range(0, j):
            older = rows[i]
            if pd.isna(newer['CreatedDate']) or pd.isna(older['CreatedDate']):
                continue
            if (newer['CreatedDate'] - older['CreatedDate']).days > window_days:
                continue
            
            # Create async task for LLM call
            task = ask_llm_async(newer, older, semaphore)
            tasks.append(task)
            task_metadata.append({'newer_idx': j, 'older_idx': i})
    
    # Execute all tasks concurrently
    if tasks:
        results = await asyncio.gather(*tasks)
        
        # Process results
        for j in range(1, len(rows)):
            newer = rows[j]
            matches = []
            
            # Find all results for this newer case
            for idx, result in enumerate(results):
                if task_metadata[idx]['newer_idx'] == j:
                    merge = (result.get("merge","No").strip().lower() == "yes")
                    target = (result.get("target_case_number","") or "").strip()
                    older = rows[task_metadata[idx]['older_idx']]
                    
                    # FIX: Normalize case numbers for comparison
                    normalized_target = normalize_case_number(target)
                    normalized_older_case = normalize_case_number(older['CaseNumber'])
                    normalized_newer_case = normalize_case_number(newer['CaseNumber'])
                    
                    # FIX: Check if merge is yes
                    if merge:
                        # If target is empty or matches the older case number, use older
                        if normalized_target == "" or normalized_target == normalized_older_case:
                            matches.append({
                                'older': older,
                                'reason': result.get("reason","").strip()
                            })
                        else:
                            # If target is specified and different, try to find it in rows
                            # This handles cases where LLM suggests merging to a different case
                            target_found = False
                            for r in rows:
                                if normalize_case_number(r['CaseNumber']) == normalized_target:
                                    # Make sure we're not merging to ourselves
                                    if normalize_case_number(r['CaseNumber']) != normalized_newer_case:
                                        matches.append({
                                            'older': r,
                                            'reason': result.get("reason","").strip()
                                        })
                                        target_found = True
                                        break
                            
                            # If target not found but merge is yes, still use older as fallback
                            if not target_found:
                                matches.append({
                                    'older': older,
                                    'reason': result.get("reason","").strip()
                                })
            
            # Process matches (same logic as before)
            if matches:
                root_parents = []
                for match in matches:
                    older_case_num = match['older']['CaseNumber']
                    root_parent_num = find_root_parent(older_case_num, parent_map)
                    
                    root_parent_row = next((r for r in rows if r['CaseNumber'] == root_parent_num), match['older'])
                    root_parents.append({
                        'older': root_parent_row,
                        'reason': match['reason'],
                        'original_match': match['older']
                    })
                
                root_parents_sorted = sorted(root_parents, key=lambda x: x['older']['CreatedDate'])
                parent = root_parents_sorted[0]['older']
                raw_reason = root_parents_sorted[0]['reason']
                
                reason = normalize_reason(newer['CaseNumber'], parent['CaseNumber'], raw_reason)
                print("NEW_CASE-->",newer['CaseNumber'])
                print("TARGET_CASE-->",parent['CaseNumber'])
                print("reason2-->",reason)
                parent_map[newer['CaseNumber']] = parent['CaseNumber']
                
                account_suggestions.append({
                    "NEW_CASE": newer['CaseNumber'],
                    "New Case Subject": newer['Subject'],
                    "TARGET_CASE": parent['CaseNumber'],
                    "Merged Case Subject": parent['Subject'],
                    "AccountId": account_id,
                    "Potential_Merge": "Yes",
                    "Reason": reason,
                    "Recommended_Assignee": parent.get('Assignee_Lookup__c', '')
                })
                print(f"Account Suggestions for {account_id}: {len(account_suggestions)} suggestions added")
                
    
    return account_suggestions
