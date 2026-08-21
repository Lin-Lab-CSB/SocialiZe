import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


csv_file = 'test300sec20fps.csv'
fps = 20


def plot_fps_interval_delay(csv_file, fps):
    df = pd.read_csv(csv_file)

    df['timestamp'] = pd.to_datetime(df['timestamp'])

    df['time_diff'] = df['timestamp'].diff().dt.total_seconds().fillna(0)

    df['cumulative_time'] = df['time_diff'].cumsum()

    interval_index = np.arange(0, len(df), fps)
    selected_timestamps = df.iloc[interval_index]

    selected_timestamps['interval_delay'] = selected_timestamps['cumulative_time'].diff().fillna(0)

    plt.figure(figsize=(10, 6))
    plt.plot(selected_timestamps.index, selected_timestamps['interval_delay'], marker='o', linestyle='-')
    plt.title('Delay Between Every {} Frames'.format(fps))
    plt.xlabel('Frame Number')
    plt.ylabel('Interval Delay (seconds)')
    plt.grid(True)
    plt.show()


plot_fps_interval_delay(csv_file, fps)

