# Simple one-line fix - add this right after loading the dataframe
# After: df = Helpers.getEntityData(context, '60Days merged cases')

df['CaseNumber'] = '00' + df['CaseNumber'].astype(str)
