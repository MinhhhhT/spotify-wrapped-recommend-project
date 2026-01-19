# Data Access Layer
from google.cloud import bigquery 

class BigQueryRepository: 
    def __init__(self, project_id): 
        self.client = bigquery.Client(project=project_id)

    def get_tracks_need_enrichment(self, dataset, table, limit): 
        query = f"""
            SELECT track_name, search_key
            FROM `{dataset}.{table}`
            WHERE track_uri IS NULL OR track_uri = ''
            LIMIT {limit}
        """
        return list(self.client.query(query).result())
    

