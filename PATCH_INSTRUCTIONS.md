# Fix for Empty Output Issue

## Problem
The LLM is returning merge suggestions, but they're not being captured in the output. The issue is case number format mismatch between LLM responses and dataframe values.

## Solution
Add a normalization function and fix the matching logic.

## Changes Required

### 1. Add this function BEFORE `process_account_async`:

```python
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
```

### 2. Replace the matching logic in `process_account_async` (around line where it checks `if merge and (target in ["", older['CaseNumber']])`):

**FIND THIS:**
```python
            # Find all results for this newer case
            for idx, result in enumerate(results):
                if task_metadata[idx]['newer_idx'] == j:
                    merge = (result.get("merge","No").strip().lower() == "yes")
                    # print("merge-->",merge)
                    # print("reason-->",result.get("reason","").strip())
                    
                    target = (result.get("target_case_number","") or "").strip()
                    older = rows[task_metadata[idx]['older_idx']]
                    
                    if merge and (target in ["", older['CaseNumber']]):
                        matches.append({
                            'older': older,
                            'reason': result.get("reason","").strip()
                        })
```

**REPLACE WITH:**
```python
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
```

## Why This Fixes It

1. **Case Number Normalization**: The LLM might return "00117796" while the dataframe has "117796". Normalization removes leading zeros so they match.

2. **Better Matching Logic**: The original code used `target in ["", older['CaseNumber']]` which is a string membership check. The new code explicitly normalizes and compares, making it more robust.

3. **Handles Different Targets**: If the LLM suggests merging to a different case (not the one being compared), the code now searches for it in the rows.

4. **Fallback Logic**: If the target case isn't found, it falls back to using the older case, ensuring merge suggestions aren't lost.
