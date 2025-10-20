import pandas as pd
import numpy as np
from io import StringIO
import json

# ========================================
# 1. INGREDIENT DATA PER BAR
# ========================================

ingredient_per_bar_data = """
bar_name	lbs_per_bar
Blueberry Vanilla	0.0387
Blueberry Vanilla	0.0071
Blueberry Vanilla	0.0268
Blueberry Vanilla	0.0149
Blueberry Vanilla	0.0044
Blueberry Vanilla	0.0027
Blueberry Vanilla	0.0003
Blueberry Vanilla	0.0001
Protein - Dark Chocolate	0.0284
Protein - Dark Chocolate	0.019
Protein - Dark Chocolate	0.0198
Protein - Dark Chocolate	0.0132
Protein - Dark Chocolate	0.0154
Protein - Dark Chocolate	0.0088
Protein - Dark Chocolate	0.0066
Protein - Dark Chocolate	0.0066
Protein - Dark Chocolate	0.0011
Protein - Vanilla	0.0384
Protein - Vanilla	0.0154
Protein - Vanilla	0.0198
Protein - Vanilla	0.0132
Protein - Vanilla	0.0187
Protein - Vanilla	0.0022
Protein - Vanilla	0.0088
Protein - Vanilla	0.0011
Protein - Vanilla	0.0011
Protein - Vanilla	0.0002
Almond Butter Chocolate	0.0472
Almond Butter Chocolate	0.0133
Almond Butter Chocolate	0.0228
Almond Butter Chocolate	0.004
Almond Butter Chocolate	0.004
Almond Butter Chocolate	0.0019
Almond Butter Chocolate	0.0017
Almond Butter Chocolate	0.0001
Almond Butter Vanilla	0.0494
Almond Butter Vanilla	0.019
Almond Butter Vanilla	0.0162
Almond Butter Vanilla	0.0076
Almond Butter Vanilla	0.0019
Almond Butter Vanilla	0.0007
Almond Butter Vanilla	0.0003
Lemon Cashew	0.0453
Lemon Cashew	0.0133
Lemon Cashew	0.0181
Lemon Cashew	0.0149
Lemon Cashew	0.0033
Lemon Cashew	0.0001
Vanilla Pecan	0.0584
Vanilla Pecan	0.0333
Vanilla Pecan	0.0028
Vanilla Pecan	0.0002
Vanilla Pecan	0.0002
Vanilla Pecan	0.0001
Raspberry Lemon	0.0325
Raspberry Lemon	0.0287
Raspberry Lemon	0.0038
Raspberry Lemon	0.0096
Raspberry Lemon	0.0096
Raspberry Lemon	0.0062
Raspberry Lemon	0.0028
Raspberry Lemon	0.0018
Raspberry Lemon	0.0001
Astounding Almond Butter Jelly	0.0509
Astounding Almond Butter Jelly	0.0227
Astounding Almond Butter Jelly	0.0167
Astounding Almond Butter Jelly	0.0026
Astounding Almond Butter Jelly	0.002
Astounding Almond Butter Jelly	0.0001
Creamy Cinnamon Roll	0.0538
Creamy Cinnamon Roll	0.0197
Creamy Cinnamon Roll	0.0166
Creamy Cinnamon Roll	0.0039
Creamy Cinnamon Roll	0.0003
Creamy Cinnamon Roll	0.0005
Creamy Cinnamon Roll	0.0002
Almond Butter Crunch	0.0498
Almond Butter Crunch	0.0202
Almond Butter Crunch	0.0202
Almond Butter Crunch	0.0046
Almond Butter Crunch	0.0002
ROC Chocolate Fudge	0.0448
ROC Chocolate Fudge	0.0218
ROC Chocolate Fudge	0.0171
ROC Chocolate Fudge	0.0067
ROC Chocolate Fudge	0.0046
ROC Chocolate Fudge	0.0001
Yo! Bar - Strawberry Bar	0.0343
Yo! Bar - Strawberry Bar	0.0099
Yo! Bar - Strawberry Bar	0.0032
Yo! Bar - Strawberry Bar	0.0004
Yo! Bar - Strawberry Bar	0.0054
Yo! Bar - Chocolate Brownie	0.0295
Yo! Bar - Chocolate Brownie	0.0108
Yo! Bar - Chocolate Brownie	0.0054
Yo! Bar - Chocolate Brownie	0.0054
Yo! Bar - Chocolate Brownie	0.0021
Yo! Bar - Cookie Dough	0.0328
Yo! Bar - Cookie Dough	0.0071
Yo! Bar - Cookie Dough	0.0053
Yo! Bar - Cookie Dough	0.008
Yo! Bar - Inside Out Choco Chip	0.0397
Yo! Bar - Inside Out Choco Chip	0.009
Yo! Bar - Inside Out Choco Chip	0.0021
Yo! Bar - Inside Out Choco Chip	0.0021
Yo! Bar - Inside Out Choco Chip	0.0001
Yo! Bar - Almond Butter Cookie Boogie	0.042
Yo! Bar - Almond Butter Cookie Boogie	0.0106
Yo! Bar - Almond Butter Cookie Boogie	0.0001
Yo! Bar - Almond Butter Cookie Boogie	0.0001
Yo! Bar - Berry Bounce	0.0448
Yo! Bar - Berry Bounce	0.0063
Yo! Bar - Berry Bounce	0.0009
Yo! Bar - Berry Bounce	0.0009
Yo! Bar - Lemon Splash	0.0445
Yo! Bar - Lemon Splash	0.0076
Yo! Bar - Lemon Splash	0.0008
Yo! Bar - Lemon Splash	0.0001
SANS - PB&J	0.0753
SANS - PB&J	0.0685
SANS - PB&J	0.0075
SANS - PB&J	0.0012
SANS - PB&J	0.0137
SANS - PB&J	0.0137
SANS - PB&J	0.0056
SANS - PB&J	0.0006
SANS - PB&J	0.0006
SANS - PB&J	0.0006
SANS - Peanut Butter Cacao	0.0779
SANS - Peanut Butter Cacao	0.0709
SANS - Peanut Butter Cacao	0.0141
SANS - Peanut Butter Cacao	0.0129
SANS - Peanut Butter Cacao	0.0077
SANS - Peanut Butter Cacao	0.0013
SANS - Peanut Butter Cacao	0.0006
SANS - Peanut Butter Cacao	0.0006
SANS - Peanut Butter Cacao	0.0006
SANS - Peanut Butter Cacao	0.0006
SANS - Coconut Almond Butter	0.0075
SANS - Coconut Almond Butter	0.06
SANS - Coconut Almond Butter	0.0071
SANS - Coconut Almond Butter	0.0094
SANS - Coconut Almond Butter	0.0071
SANS - Coconut Almond Butter	0.0079
SANS - Coconut Almond Butter	0.0047
SANS - Coconut Almond Butter	0.0006
SANS - Coconut Almond Butter	0.0003
SANS - Coconut Almond Butter	0.0007
SANS - Coconut Almond Butter	0.0005
SANS - Coconut Almond Butter	0.0816
SANS - Mint Cacao	0.0778
SANS - Mint Cacao	0.0506
SANS - Mint Cacao	0.0094
SANS - Mint Cacao	0.015
SANS - Mint Cacao	0.0117
SANS - Mint Cacao	0.0014
SANS - Mint Cacao	0.0009
SANS - Mint Cacao	0.0006
SANS - Mint Cacao	0.0006
SANS - Mint Cacao	0.0006
SANS - Mint Cacao	0.0001
"""

# ========================================
# 2. PRODUCTION GAP DATA
# ========================================

production_gap_data = """
barName	onHand	forecastOctober	forecastNovember	forecastDecember	octoberNeed	novemberNeed	decemberNeed	totalProductionNeeded
Adventurous Almond Butter Crunch	11802	6712	6918	7123	0	1828	7123	8951
Almond Butter Chocolate	52857	21220	18142	15605	0	0	2110	2110
Almond Butter Vanilla	10028	7773	7218	6638	0	4963	6638	11601
Astounding Almond Butter Jelly	9552	6302	5780	8365	0	2530	8365	10895
Blueberry Vanilla	29865	17684	15366	15551	0	3185	15551	18737
Cosmic Chocolate Fudge	18771	1747	1800	1854	0	0	0	0
Creamy Cinnamon Roll	32995	2100	2721	2549	0	0	0	0
Dark Chocolate Protein	12073	2271	2209	2158	0	0	0	0
Lemon Cashew	20384	6482	5942	5635	0	0	0	0
Maca Chocolate	0	237	78	78	237	78	78	393
ROC Yo! Almond Butter Cookie	0	5430	940	1023	5430	940	1023	7393
ROC Yo! Berry Bounce	4066	9132	4978	7669	5066	4978	7669	17713
ROC Yo! Inside Out Choco Chip	18523	4311	1920	3814	0	0	0	0
Raspberry Lemon	3780	14434	8966	15151	10654	8966	15151	34771
Sweet Vanilla Protein	9396	2502	2502	2539	0	0	0	0
Vanilla Pecan	25493	9216	9308	9710	0	0	2741	2741
Yo! Chocolate Brownie	21780	27013	27214	27415	5233	27214	27415	59862
Yo! Cookie Dough	82839	38880	37127	35993	0	0	29161	29161
Yo! Mango	0	446	363	281	446	363	281	1090
Yo! Strawberry	34952	7378	5411	6342	0	0	0	0
"""

# ========================================
# 3. INGREDIENT INVENTORY DATA
# ========================================

ingredient_inventory_data = """
ingredient	totalOnHand	october_Need	november_Need	december_Need	totalNeed3m	october_Gap	november_Gap	december_Gap	actionNeeded
Almond Butter	0	31.92	31.36	48.31	111.59	-31.92	-63.28	-111.59	Order 31.92 lbs by October
Almond Butter - Organic	7560	28.26	274.81	689.95	993.02	7531.74	7256.93	6566.98	Sufficient
Almond Butter - ROC	22881.08	57.56	46.89	154.73	259.18	22823.52	22776.63	22621.9	Sufficient
Almonds - California - Organic	26000	0	179.66	570.95	750.61	26000	25820.34	25249.39	Sufficient
Almonds - ROC	5370.66	0	36.93	143.88	180.81	5370.66	5333.73	5189.85	Sufficient
Blueberries	0	4.56	4.48	6.9	15.94	-4.56	-9.04	-15.94	Order 4.56 lbs by October
Blueberries - Organic	2821.67	0	14.01	68.42	82.44	2821.67	2807.66	2739.23	Sufficient
Cacao Butter - Organic	1703.67	0	37.72	50.45	88.17	1703.67	1665.95	1615.5	Sufficient
Cacao Nibs - Organic	399.39	0	0	8.44	8.44	399.39	399.39	390.95	Sufficient
Cacao Powder - Organic	641.28	10.99	57.15	61.16	129.3	630.29	573.14	511.98	Sufficient
Chia Seeds	0	0	0	7.67	7.67	0	0	-7.67	Order 7.67 lbs by December
Chia Seeds - Organic	1996.61	29.83	43.13	101.03	174	1966.78	1923.64	1822.61	Sufficient
Cinnamon Powder	0	0	0	0.55	0.55	0	0	-0.55	Order 0.55 lbs by December
Date Paste - Al Barakah - Organic	0	305.77	625.76	2420.65	3352.17	-305.77	-931.53	-3352.17	Order 305.77 lbs by October
Date Paste - ROC	12905.53	455.02	482.31	1167.04	2104.36	12450.51	11968.21	10801.17	Sufficient
Date Paste - Royal Palm	0	0	0	160.07	160.07	0	0	-160.07	Order 160.07 lbs by December
Date Paste - Royal Palm - Organic	14513.84	154.37	802.81	808.74	1765.93	14359.47	13556.65	12747.91	Sufficient
Date Powder - Organic	6458.14	97	350.6	671.11	1118.71	6361.14	6010.54	5339.43	Sufficient
Fig Paste - Organic	489.29	346.26	291.4	492.41	1130.06	143.04	-148.36	-640.77	Order 148.36 lbs by November
Hemp Seeds - Organic	199.48	102.28	86.07	145.45	333.8	97.2	11.13	-134.32	Order 134.32 lbs by December
Lemon Powder - Organic	71.11	19.18	16.14	27.27	62.59	51.93	35.79	8.52	Sufficient
Organic Almond Butter	0	0	57.43	189.89	247.32	0	-57.43	-247.32	Order 57.43 lbs by November
Organic Almonds	0	0	42.25	139.7	181.95	0	-42.25	-181.95	Order 42.25 lbs by November
Organic Pea Protein Crisps	5939.8	0	14.99	54.51	69.5	5939.8	5924.81	5870.3	Sufficient
Organic Pecans - Fancy Medium Pieces	0	0	0	91.28	91.28	0	0	-91.28	Order 91.28 lbs by December
Organic Strawberries	0	0	5.06	16.73	21.79	0	-5.06	-21.79	Order 5.06 lbs by November
Raspberry Powder - Organic	99.36	66.05	55.59	93.94	215.58	33.31	-22.28	-116.22	Order 22.28 lbs by November
Sea Salt	536.55	1.61	5.4	10.57	17.58	534.94	529.54	518.97	Sufficient
Strawberries	0	4.56	4.48	6.9	15.94	-4.56	-9.04	-15.94	Order 4.56 lbs by October
Sunflower Seed Butter - Organic	1.9	102.28	86.07	145.45	333.8	-100.38	-186.45	-331.9	Order 100.38 lbs by October
Unsweetened Dark Chocolate - Organic	2173.83	28.26	146.96	389.77	564.98	2145.57	1998.62	1608.85	Sufficient
Vanilla (Ground) - Organic	127.95	0.54	2.54	6.76	9.84	127.41	124.87	118.11	Sufficient
Vanilla - Ground	0	0	0	0.55	0.55	0	0	-0.55	Order 0.55 lbs by December
"""

# ========================================
# 4. SINGLE PACK DATA
# ========================================

single_pack_data = """
bar_name	packaging_item	Total_OnHand	october_Need	november_Need	december_Need	Total_Need_3mo	october_Gap	november_Gap	december_Gap	Action_Needed
Adventurous Almond Butter Crunch	Single Bar Packaging - Almond Butter Crunch	55000	0	1828	7123	8951	55000	53172	46049	Sufficient
Almond Butter Chocolate	Single Bar Packaging - Almond Butter Chocolate	73140	0	0	2110	2110	73140	73140	71030	Sufficient
Almond Butter Vanilla	Single Bar Packaging - Almond Butter Vanilla	35496	0	4963	6638	11601	35496	30533	23895	Sufficient
Astounding Almond Butter Jelly	Single Bar Packaging - Astounding Almond Butter Jelly	68575	0	2530	8365	10895	68575	66045	57680	Sufficient
Blueberry Vanilla	Single Bar Packaging - Blueberry Vanilla	668357	0	3185	15551	18736	668357	665172	649621	Sufficient
Cosmic Chocolate Fudge	Single Bar Packaging - Cosmic Chocolate Fudge	63369	0	0	0	0	63369	63369	63369	Sufficient
Creamy Cinnamon Roll	Single Bar Packaging - Creamy Cinnamon Roll	52928	0	0	0	0	52928	52928	52928	Sufficient
Dark Chocolate Protein	Single Bar Packaging - Protein Dark Chocolate	30000	0	0	0	0	30000	30000	30000	Sufficient
Lemon Cashew	Single Bar Packaging - Lemon Cashew	31339	0	0	0	0	31339	31339	31339	Sufficient
Maca Chocolate	<NA>	0	237	78	78	393	-237	-315	-393	Order 237 units by October
ROC Yo! Almond Butter Cookie	Single Bar Packaging - Yumster Yo! Almond Butter Cookie Boogie	104603	5430	940	1023	7393	99173	98233	97210	Sufficient
ROC Yo! Berry Bounce	Single Bar Packaging - Yumster Yo! Berry Bounce	95547	5066	4978	7669	17713	90481	85503	77834	Sufficient
ROC Yo! Inside Out Choco Chip	Single Bar Packaging - Yumster Yo! Inside Out Choco Chip	54126	0	0	0	0	54126	54126	54126	Sufficient
Raspberry Lemon	Single Bar Packaging - Raspberry Lemon	8399	10654	8966	15151	34771	-2255	-11221	-26372	Order 2255 units by October
Sweet Vanilla Protein	Single Bar Packaging - Protein Vanilla	30000	0	0	0	0	30000	30000	30000	Sufficient
Vanilla Pecan	Single Bar Packaging - Lone Star Vanilla Pecan	21382	0	0	2741	2741	21382	21382	18641	Sufficient
Yo! Chocolate Brownie	Single Bar Packaging - Yumster Yo! Chocolate Brownie	95478	5233	27214	27415	59862	90245	63031	35616	Sufficient
Yo! Cookie Dough	Single Bar Packaging - Yumster Yo! Cookie Dough	150102	0	0	29161	29161	150102	150102	120941	Sufficient
Yo! Mango	Single Bar Packaging - Yumster Yo! Mango	71043	446	363	281	1090	70597	70234	69953	Sufficient
Yo! Strawberry	Single Bar Packaging - Yumster Yo! Strawberry	54834	0	0	0	0	54834	54834	54834	Sufficient
"""

# ========================================
# 5. MULTI PACK DATA
# ========================================

multi_pack_data = """
bar_name	packaging_item	pack_size	Total_OnHand	october_Boxes_Need	november_Boxes_Need	december_Boxes_Need	Total_Boxes_Need_3mo	october_Box_Gap	november_Box_Gap	december_Box_Gap	Action_Needed
Adventurous Almond Butter Crunch	10 Pack Caddy - Almond Butter Crunch	10	6659	0	183	713	896	6659	6476	5763	Sufficient
Almond Butter Chocolate	12 Pack Caddy - Almond Butter Chocolate	12	12492	0	0	176	176	12492	12492	12316	Sufficient
Almond Butter Vanilla	12 pack caddy - Almond Butter Vanilla	12	5581	0	414	554	968	5581	5167	4613	Sufficient
Astounding Almond Butter Jelly	10 Pack Caddy - Almond Butter Jelly	10	7174	0	253	837	1090	7174	6921	6084	Sufficient
Blueberry Vanilla	12 Pack Caddy - Blueberry Vanilla	12	15004	0	266	1296	1562	15004	14738	13442	Sufficient
Cosmic Chocolate Fudge	10 Pack Caddy - Chocolate Fudge	10	6598	0	0	0	0	6598	6598	6598	Sufficient
Creamy Cinnamon Roll	10 Pack Caddy - Cinnamon Roll	10	5997	0	0	0	0	5997	5997	5997	Sufficient
Lemon Cashew	12 Pack Caddy - Lemon Cashew	12	4380	0	0	0	0	4380	4380	4380	Sufficient
ROC Yo! Almond Butter Cookie	5 Pack Caddy - ROC Yo! Almond Butter Cookie	5	15139	1086	188	205	1479	14053	13865	13660	Sufficient
ROC Yo! Berry Bounce	5 Pack Caddy - ROC Yo! Berry Bounce	5	15037	1014	996	1534	3544	14023	13027	11493	Sufficient
ROC Yo! Inside Out Choco Chip	5 Pack Caddy - ROC Yo! Inside Out Choco Chip	5	6330	0	0	0	0	6330	6330	6330	Sufficient
Raspberry Lemon	12 Pack Caddy - Raspberry Lemon	12	2111	888	748	1263	2899	1223	475	-788	Order 788 boxes by December
Vanilla Pecan	12 Pack Caddy - Vanilla Pecan	12	6312	0	0	229	229	6312	6312	6083	Sufficient
"""

# Parse all data into DataFrames
df_ingredients_per_bar = pd.read_csv(StringIO(ingredient_per_bar_data), sep='\t')
df_production_gap = pd.read_csv(StringIO(production_gap_data), sep='\t')
df_ingredient_inventory = pd.read_csv(StringIO(ingredient_inventory_data), sep='\t')
df_single_pack = pd.read_csv(StringIO(single_pack_data), sep='\t')
df_multi_pack = pd.read_csv(StringIO(multi_pack_data), sep='\t')

# Normalize bar names for consistent joining
def normalize_bar_name(name):
    """Normalize bar names to ensure consistent matching"""
    if pd.isna(name):
        return name
    
    name_map = {
        'Protein - Dark Chocolate': 'Dark Chocolate Protein',
        'Protein - Vanilla': 'Sweet Vanilla Protein',
        'Almond Butter Crunch': 'Adventurous Almond Butter Crunch',
        'ROC Chocolate Fudge': 'Cosmic Chocolate Fudge',
        'Yo! Bar - Strawberry Bar': 'Yo! Strawberry',
        'Yo! Bar - Chocolate Brownie': 'Yo! Chocolate Brownie', 
        'Yo! Bar - Cookie Dough': 'Yo! Cookie Dough',
        'Yo! Bar - Inside Out Choco Chip': 'ROC Yo! Inside Out Choco Chip',
        'Yo! Bar - Almond Butter Cookie Boogie': 'ROC Yo! Almond Butter Cookie',
        'Yo! Bar - Berry Bounce': 'ROC Yo! Berry Bounce',
        'Yo! Bar - Lemon Splash': 'Yo! Lemon Splash',
        'SANS - PB&J': 'SANS PB&J',
        'SANS - Peanut Butter Cacao': 'SANS Peanut Butter Cacao',
        'SANS - Coconut Almond Butter': 'SANS Coconut Almond Butter',
        'SANS - Mint Cacao': 'SANS Mint Cacao'
    }
    
    return name_map.get(name, name)

# Apply normalization
df_ingredients_per_bar['bar_name'] = df_ingredients_per_bar['bar_name'].apply(normalize_bar_name)
df_production_gap['barName'] = df_production_gap['barName'].apply(normalize_bar_name)

# Group ingredients per bar and add ingredient numbers
df_ingredients_grouped = df_ingredients_per_bar.groupby('bar_name')['lbs_per_bar'].apply(list).reset_index()
df_ingredients_grouped['total_lbs_per_bar'] = df_ingredients_grouped['lbs_per_bar'].apply(sum)
df_ingredients_grouped['num_ingredients'] = df_ingredients_grouped['lbs_per_bar'].apply(len)

# Create the master consolidated DataFrame
print("Creating Master Consolidated DataFrame...")
print("="*80)

# Start with production gap as the base
master_df = df_production_gap.copy()
master_df.rename(columns={'barName': 'bar_name'}, inplace=True)

# Merge ingredient recipe data
master_df = master_df.merge(
    df_ingredients_grouped[['bar_name', 'lbs_per_bar', 'total_lbs_per_bar', 'num_ingredients']], 
    on='bar_name', 
    how='left'
)

# Calculate ingredient needs based on production needs
def calculate_ingredient_needs(row):
    try:
        lbs_list = row.get('lbs_per_bar', None)
        if lbs_list is None or (isinstance(lbs_list, float) and pd.isna(lbs_list)):
            return pd.Series([None, None, None])
        
        if not isinstance(lbs_list, list):
            return pd.Series([None, None, None])
        
        oct_need = sum([lb * row['octoberNeed'] for lb in lbs_list]) if lbs_list else 0
        nov_need = sum([lb * row['novemberNeed'] for lb in lbs_list]) if lbs_list else 0
        dec_need = sum([lb * row['decemberNeed'] for lb in lbs_list]) if lbs_list else 0
        
        return pd.Series([oct_need, nov_need, dec_need])
    except:
        return pd.Series([None, None, None])

master_df[['oct_ingredient_lbs', 'nov_ingredient_lbs', 'dec_ingredient_lbs']] = master_df.apply(
    calculate_ingredient_needs, axis=1
)

# Merge single packaging data
single_pack_clean = df_single_pack[['bar_name', 'packaging_item', 'Total_OnHand', 'october_Gap', 
                                    'november_Gap', 'december_Gap', 'Action_Needed']]
single_pack_clean.columns = ['bar_name', 'single_pack_item', 'single_pack_onhand', 
                             'single_pack_oct_gap', 'single_pack_nov_gap', 
                             'single_pack_dec_gap', 'single_pack_action']

master_df = master_df.merge(single_pack_clean, on='bar_name', how='left')

# Merge multi-pack data
multi_pack_clean = df_multi_pack[['bar_name', 'packaging_item', 'pack_size', 'Total_OnHand',
                                  'october_Box_Gap', 'november_Box_Gap', 'december_Box_Gap', 
                                  'Action_Needed']]
multi_pack_clean.columns = ['bar_name', 'multi_pack_item', 'pack_size', 'multi_pack_onhand',
                           'multi_pack_oct_gap', 'multi_pack_nov_gap', 'multi_pack_dec_gap',
                           'multi_pack_action']

master_df = master_df.merge(multi_pack_clean, on='bar_name', how='left')

# Add calculated analysis fields
master_df['total_3mo_forecast'] = master_df['forecastOctober'] + master_df['forecastNovember'] + master_df['forecastDecember']
master_df['inventory_coverage_months'] = master_df.apply(
    lambda x: x['onHand'] / ((x['total_3mo_forecast'] / 3) if x['total_3mo_forecast'] > 0 else 1), axis=1
)

# Production feasibility check
def check_production_feasibility(row):
    constraints = []
    
    # Check single pack constraint
    if pd.notna(row['single_pack_oct_gap']) and row['single_pack_oct_gap'] < 0:
        constraints.append(f"Single pack shortage: {abs(row['single_pack_oct_gap'])} units")
    
    # Check multi-pack constraint  
    if pd.notna(row['multi_pack_dec_gap']) and row['multi_pack_dec_gap'] < 0:
        constraints.append(f"Multi-pack shortage: {abs(row['multi_pack_dec_gap'])} boxes")
    
    if constraints:
        return "BLOCKED: " + "; ".join(constraints)
    elif row['totalProductionNeeded'] > 0:
        return "FEASIBLE with current inventory"
    else:
        return "NO PRODUCTION NEEDED"

master_df['production_status'] = master_df.apply(check_production_feasibility, axis=1)

# Add priority scoring
def calculate_priority_score(row):
    score = 0
    
    # High production need
    if row['totalProductionNeeded'] > 10000:
        score += 3
    elif row['totalProductionNeeded'] > 5000:
        score += 2
    elif row['totalProductionNeeded'] > 0:
        score += 1
    
    # Low inventory coverage
    if row['inventory_coverage_months'] < 1:
        score += 3
    elif row['inventory_coverage_months'] < 2:
        score += 2
    elif row['inventory_coverage_months'] < 3:
        score += 1
    
    # Packaging constraints
    if 'BLOCKED' in str(row['production_status']):
        score += 5
    
    return score

master_df['priority_score'] = master_df.apply(calculate_priority_score, axis=1)
master_df['priority_level'] = master_df['priority_score'].apply(
    lambda x: 'CRITICAL' if x >= 7 else 'HIGH' if x >= 4 else 'MEDIUM' if x >= 2 else 'LOW'
)

# Sort by priority
master_df = master_df.sort_values('priority_score', ascending=False)

# Display summary
print("\n📊 MASTER CONSOLIDATED DATAFRAME SUMMARY")
print("="*80)
print(f"Total Bars in System: {len(master_df)}")
print(f"Bars Needing Production: {(master_df['totalProductionNeeded'] > 0).sum()}")
print(f"Total Bars to Produce (3 months): {master_df['totalProductionNeeded'].sum():,.0f}")
print(f"Critical Priority Bars: {(master_df['priority_level'] == 'CRITICAL').sum()}")
print(f"Bars with Packaging Constraints: {master_df['production_status'].str.contains('BLOCKED').sum()}")

print("\n🔝 TOP 5 PRIORITY BARS:")
print("-"*80)
top_bars = master_df.head(5)[['bar_name', 'onHand', 'totalProductionNeeded', 
                               'priority_level', 'production_status']]
for idx, row in top_bars.iterrows():
    print(f"• {row['bar_name']}")
    print(f"  On Hand: {row['onHand']:,} | Need to Produce: {row['totalProductionNeeded']:,}")
    print(f"  Priority: {row['priority_level']} | Status: {row['production_status']}")
    print()

# Save to CSV for LLM use
master_df.to_csv('/workspace/master_consolidated_data.csv', index=False)
print(f"\n✅ Master DataFrame saved to: /workspace/master_consolidated_data.csv")
print(f"Shape: {master_df.shape[0]} rows x {master_df.shape[1]} columns")

# Also save as JSON for structured queries
master_df.to_json('/workspace/master_consolidated_data.json', orient='records', indent=2)
print(f"✅ Also saved as JSON: /workspace/master_consolidated_data.json")

print("\n" + "="*80)
print("FINAL DATAFRAME STRUCTURE")
print("="*80)
print("\nColumns in Master DataFrame:")
for i, col in enumerate(master_df.columns, 1):
    print(f"{i:2}. {col}")

print("\n" + "="*80)
print("SAMPLE RECORD - Complete View (Raspberry Lemon)")
print("="*80)

# Show complete record for Raspberry Lemon
sample = master_df[master_df['bar_name'] == 'Raspberry Lemon'].to_dict('records')
if sample:
    sample_record = sample[0]
    for key, value in sample_record.items():
        if isinstance(value, list):
            print(f"{key}: {value[:3]}... [{len(value)} items]")
        else:
            print(f"{key}: {value}")
else:
    print("Raspberry Lemon not found in data")

print("\n✅ CONSOLIDATION COMPLETE!")
print("The master DataFrame is now ready for LLM queries and analysis.")