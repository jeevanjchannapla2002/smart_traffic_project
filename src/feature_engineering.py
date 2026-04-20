import numpy as np

def calculate_heading(lat1, lon1, lat2, lon2):
    dLon = np.radians(lon2 - lon1)

    lat1 = np.radians(lat1)
    lat2 = np.radians(lat2)

    x = np.sin(dLon) * np.cos(lat2)
    y = np.cos(lat1)*np.sin(lat2) - np.sin(lat1)*np.cos(lat2)*np.cos(dLon)

    bearing = np.degrees(np.arctan2(x, y))

    return (bearing + 360) % 360


def add_heading(df):
    headings = []

    for i in range(len(df) - 1):
        h = calculate_heading(
            df.iloc[i]['lat'], df.iloc[i]['lon'],
            df.iloc[i+1]['lat'], df.iloc[i+1]['lon']
        )
        headings.append(h)

    headings.append(headings[-1])
    df['heading'] = headings

    return df