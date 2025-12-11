#################################################
# Script to extract and process Toronto
# Development Applications Data
#################################################

from pathlib import Path
from pyproj import Transformer
import pandas as pd
import requests

## You can edit these constants as applicable
DATA_SOURCE_URL = "https://ckan0.cf.opendata.inter.prod-toronto.ca/dataset/0aa7e480-9b48-4919-98e0-6af7615b7809/resource/77f8a66a-bd43-40e6-b6c9-12a2b03a5032/download/Development%20Applications.csv"
BUFFER = pd.Timedelta(days=3*365)
TIME_POINTS = ["2015-11-03", "2020-02-18"]
FILENAME = "toronto_development_applications.csv"

# Most data points use this coordinate system
in_crs = "EPSG:2019"
out_crs = "EPSG:4326"


if not Path(FILENAME).is_file(): 
    response = requests.get(DATA_SOURCE_URL)
    if response.status_code == 200:
        with open(FILENAME, 'wb') as f:
            f.write(response.content)
    else:
        print("Error retrieving data file")
        exit(1)

transformer = Transformer.from_crs(in_crs, out_crs, always_xy=True)

df = pd.read_csv(FILENAME)

df = df.groupby("APPLICATION#", group_keys=False).sample(n=1, random_state=42)

df["lon"], df["lat"] = transformer.transform(df["X"].values, df["Y"].values)

df = df[(df["lat"] < 44) & (df["lat"] > 43.5) & (df["lon"] < -79) & (df["lon"] > -79.7)]
df["DATE_SUBMITTED"] = pd.to_datetime(df["DATE_SUBMITTED"])

for point in TIME_POINTS:
    point_date = pd.to_datetime(point)
    before_df = df[(df["DATE_SUBMITTED"] > (point_date - BUFFER)) & (df["DATE_SUBMITTED"] < point_date)]
    after_df = df[(df["DATE_SUBMITTED"] < (point_date + BUFFER)) & (df["DATE_SUBMITTED"] > point_date)]

    before_df.to_csv(f"apps_before_{point}.csv")
    after_df.to_csv(f"apps_after_{point}.csv")

