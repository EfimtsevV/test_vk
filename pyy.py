import pandas as pd

df = pd.read_csv('dataFrame.csv', parse_dates=['time_t'])

launches = df[
    (df['eventname'] == 'launch') &
    (df['time_t'] >= '2024-03-01') &
    (df['product'].notnull())]

launches_grouped = launches.groupby('userid', as_index=False).agg(launch_time=('time_t', 'min'))
launches_grouped['week_start'] = launches_grouped['launch_time'].dt.to_period('W').dt.start_time
launches_grouped['week_plus_14'] = launches_grouped['launch_time'] + pd.Timedelta(days=14)

updates = df[(df['eventname'] == 'update') &(df['product'].notnull())][['userid', 'time_t']]

merged = pd.merge(
    launches_grouped[['userid', 'launch_time', 'week_start', 'week_plus_14']],
    updates,
    on='userid',
    how='left')

merged['valid_update'] = ((merged['time_t'] >= merged['launch_time']) & (merged['time_t'] <= merged['week_plus_14']))

user_agg = merged.groupby(['userid', 'week_start'], as_index=False).agg(update_users=('valid_update', 'max'))
user_agg['update_users'] = user_agg['update_users'].astype(int)

result = user_agg.groupby('week_start', as_index=False).agg(users=('userid', 'count'), update_sum=('update_users', 'sum'))
result['CR'] = round(100.0 * result['update_sum'] / result['users'], 2)
result = result.rename(columns={'week_start': 'week'}).sort_values('week')

print(result)