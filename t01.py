from nba_api.stats.endpoints import commonallplayers

df = commonallplayers.CommonAllPlayers(is_only_current_season=0).get_data_frames()[0]
print(df.columns)
print(df.head())
