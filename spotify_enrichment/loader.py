# Load BigQuery

import pandas as pd
import pandas_gbq

class BigQueryLoader: 
    def __init__(self, project_id, dataset, table): 
        self.table = f"{project_id}.{dataset}.{table}"
        self.project_id = project_id
    
    def append(self, records): 
        if not records: 
            return 
        
        df = pd.DataFrame(records)
        pandas_gbq.to_gbq(
            df, 
            self.table, 
            project_id = self.project_id, 
            if_exists = "append"
        )