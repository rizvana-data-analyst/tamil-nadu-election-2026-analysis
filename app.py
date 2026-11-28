import pandas as pd

# 1. Load
df21 = pd.read_csv('tn_2021_results.csv')
df26 = pd.read_csv('tn_2026_results.csv')

def get_winners(df):
    winners = df.loc[df.groupby('ac_number')['votes'].idxmax()].copy()
    # calculate margin & win%
    winners['total_votes'] = winners['ac_number'].map(df.groupby('ac_number')['votes'].sum())
    winners['win_pct'] = winners['votes'] / winners['total_votes'] * 100
    # second place
    df_sorted = df.sort_values(['ac_number','votes'], ascending=[True, False])
    second = df_sorted.groupby('ac_number').nth(1)['votes']
    winners['second_votes'] = winners['ac_number'].map(second).fillna(0)
    winners['margin'] = winners['votes'] - winners['second_votes']
    return winners

w21 = get_winners(df21)
w26 = get_winners(df26)

# 2. Alliance Mapping - OUR EXTRA
alliance_map = {
    'DMK':'DMK+', 'INC':'DMK+', 'VCK':'DMK+', 'CPI':'DMK+', 'CPM':'DMK+',
    'AIADMK':'AIADMK+', 'BJP':'AIADMK+', 'PMK':'AIADMK+',
    'TVK':'TVK+', 'NTK':'Others', 'NOTA':'Others', 'DMDK':'Others'
}
w21['alliance'] = w21['party'].map(alliance_map).fillna('Others')
w26['alliance'] = w26['party'].map(alliance_map).fillna('Others')

# 3. Merge & Insights
merged = w21.merge(w26, on='ac_number', suffixes=('_21','_26'))
merged['flipped'] = merged['party_21'] != merged['party_26']
merged['vote_pct_change'] = merged['win_pct_26'] - merged['win_pct_21']

# EXTRA INSIGHTS - Resume ku
print("Total Flips:", merged['flipped'].sum(), "/ 234")
print("\nRegion-wise Flip %:")
print(merged.groupby('region_21')['flipped'].mean()*100)

print("\nTop 5 Biggest Upsets (High margin 2021 but lost in 2026):")
upsets = merged[(merged['margin_21'] > 20000) & (merged['flipped'])].sort_values('margin_21', ascending=False).head(5)
print(upsets[['constituency_21','party_21','party_26','margin_21']])

# 4. Export for Power BI
merged.to_csv('tn_final_for_powerbi.csv', index=False)
print("\n✅ File created: tn_final_for_powerbi.csv - Use this in Power BI!")
# --- Vote Share Story - OUR EXTRA ---
print("\n--- Vote Share 2026 ---")
total_26 = df26['votes'].sum()
party_votes_26 = df26.groupby('party')['votes'].sum().sort_values(ascending=False)
vote_share_26 = (party_votes_26 / total_26 * 100).round(2)
print(vote_share_26)

print("\n--- Vote Share 2021 ---")
total_21 = df21['votes'].sum()
party_votes_21 = df21.groupby('party')['votes'].sum().sort_values(ascending=False)
vote_share_21 = (party_votes_21 / total_21 * 100).round(2)
print(vote_share_21)

print("\n--- DMK Drop ---")
print("DMK 2021:", vote_share_21.get('DMK', 0))
print("DMK 2026:", vote_share_26.get('DMK', 0))
print("Drop:", round(vote_share_21.get('DMK', 0) - vote_share_26.get('DMK', 0), 2))