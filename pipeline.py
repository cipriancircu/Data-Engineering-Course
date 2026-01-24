import pandas as pd
import pyarrow.parquet as pq
from urllib.request import urlretrieve
import sys
from pathlib import Path
from sqlalchemy import create_engine
import click

##routine for fetching taxi data regardless of dataset or date
#tp : string that can be yellow, green, fhv (for hire vehicle) or fhvhv (for hire vehicle high volume)
#year : integer
#month: integer that will automatically be set in %02d format
def fetch_data(tp:str, file_name):
    if (tp not in ['yellow', 'green', 'fhv', 'fhvhv']):
        print("Invalid Vehicle Type")
    url_base='https://d37ci6vzurychx.cloudfront.net/trip-data/'
    
    url=url_base+file_name
    urlretrieve(url, file_name)

##function for reading the data using parquet and then pushing it into the database
#
def read_and_upload(tp,file_name,pg_user,pg_pass,pg_host,pg_port,pg_db):
    url_dataset=f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}'
    
    engine = create_engine(url_dataset)
    
    dtype = {
        "VendorID": "Int64",
        "passenger_count": "Int64",
        "trip_distance": "float64",
        "RatecodeID": "Int64",
        "store_and_fwd_flag": "string",
        "PULocationID": "Int64",
        "DOLocationID": "Int64",
        "payment_type": "Int64",
        "fare_amount": "float64",
        "extra": "float64",
        "mta_tax": "float64",
        "tip_amount": "float64",
        "tolls_amount": "float64",
        "improvement_surcharge": "float64",
        "total_amount": "float64",
        "congestion_surcharge": "float64"
    }

    parse_dates = [
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime"
    ]
        
    parquet_file = pq.ParquetFile(
        file_name
    )

    count=0
    for batch in parquet_file.iter_batches(batch_size=1000):
        print(count)
        df_chunk=batch.to_pandas()
        if(count==0):
            df_chunk.head(0).to_sql(name=tp, con=engine, if_exists="replace", index=False)

        df_chunk.to_sql(name=tp, con=engine, if_exists='append', index=False)
        count+=1
    
    df = pd.read_csv ('taxi_zone_lookup.csv')
    df.head(n=0).to_sql(name='zones',con=engine, if_exists='replace')
    df.to_sql(name='zones', con=engine, if_exists='append')

    
###click definition for setting automatic connection to the database
@click.command()
@click.option('--tp', default='green', help='Target table name')
@click.option('--year', default=2025, help='Year for input data')
@click.option('--month', default=11, help='Month for input data')
@click.option('--pg-user', default='root', help='PostgreSQL password')
@click.option('--pg-pass', default='root', help='PostgreSQL password')
@click.option('--pg-host', default='localhost', help='PostgreSQL host')
@click.option('--pg-port', default=5432, type=int, help='PostgreSQL port')
@click.option('--pg-db', default='ny_taxi', help='PostgreSQL database name')

##main function
#it uses as inputs vehicle type, year and month of the desired dataset
def main(tp,year,month,pg_user,pg_pass,pg_host,pg_port,pg_db):
    file_name=f'{tp}_tripdata_{year}-{month:02d}.parquet'
    fetch_data(tp, file_name)
    read_and_upload(tp,file_name,pg_user,pg_pass,pg_host,pg_port,pg_db)

if __name__ == "__main__":
    main()
