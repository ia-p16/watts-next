import time
from pandas import DataFrame
import pandas
import sparql_dataframe
import os

# Gets the name, URI, INSEE code, population and area in square kilometers
def get_wikidata_sparql_query(query_limit = 1000, query_offset = 0):
    return f"""PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX bd: <http://www.bigdata.com/rdf#>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
PREFIX psv: <http://www.wikidata.org/prop/statement/value/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX wikibase: <http://wikiba.se/ontology#>
        SELECT DISTINCT ?item ?itemLabel ?insee ?pop ?area ?popDate WHERE {{
            SERVICE wikibase:label {{ bd:serviceParam wikibase:language "[AUTO_LANGUAGE],mul,en". }}
            {{
                SELECT DISTINCT ?item ?insee ?pop ?area ?popDate WHERE {{
                    ?item p:P31 ?statement0.
                    ?statement0 (ps:P31/(wdt:P279*)) wd:Q3266850. # Type: Commune
                    {{
                        ?item p:P374 ?inseeStatement.
                        ?inseeStatement (ps:P374) ?insee. # We only retrieve cities with insee codes

                        OPTIONAL {{
                            ?item p:P1082 ?popStatement.
                            ?popStatement (psv:P1082/wikibase:quantityAmount) ?pop . # Population
                            ?popStatement pq:P585 ?popDate . # Population data retrieval
                        }}
                        
                        OPTIONAL {{
                            ?item p:P2046 ?areaStatement .
                            ?areaStatement (psv:P2046/wikibase:quantityAmount) ?area . # Area
                        }}
                    }}
                }} 
                LIMIT {query_limit}
                OFFSET {query_offset}
            }}
        }}
"""

# Gets only the population and insee code from the INSEE endpoint
def get_insee_sparql_query(query_limit = 1000, query_offset = 0):
    return f"""PREFIX idemo:<http://rdf.insee.fr/def/demo#>
    PREFIX igeo:<http://rdf.insee.fr/def/geo#>
    PREFIX owl:<http://www.w3.org/2002/07/owl#>
            SELECT DISTINCT ?insee ?popTotale ?date WHERE {{
                    ?commune igeo:codeINSEE ?insee.
                    ?commune owl:sameAs ?communeAlias .
                    ?communeAlias idemo:population ?popLeg .
                    ?popLeg idemo:populationTotale ?popTotale ; idemo:date ?date .
            }}
            LIMIT {query_limit}
            OFFSET {query_offset}
"""



def retrieve_result_by_pagination(endpoint: str, query_gen, result_filename: str, query_limit = 1000, too_many_request_delay_seconds = 60, too_many_request_tries_max = 3) -> DataFrame:
    query_offset = 0
    too_many_request_tries = 0

    query_string = query_gen(query_limit=query_limit, query_offset=query_offset)
    results: DataFrame = sparql_dataframe.get(endpoint, query_string, True)
    final_result: DataFrame = results
    print(f"{len(final_result)} cities found.")

    query_offset = query_offset + query_limit
    query_string = query_gen(query_limit=query_limit, query_offset=query_offset)

    while len(results) >= query_limit:
        try:
            results = sparql_dataframe.get(endpoint, query_string, True)
            final_result = pandas.concat([final_result, results])
            print(f"{len(final_result)} cities found.")
            too_many_request_tries = 0
            query_offset = query_offset + query_limit
            query_string = query_gen(query_limit=query_limit, query_offset=query_offset)
        except:
            if too_many_request_tries >= too_many_request_tries_max:
                raise TimeoutError("Too many failed tries")
            too_many_request_tries += 1
            print(f"Delaying the query attempt ({too_many_request_tries} attempt)")
            time.sleep(too_many_request_delay_seconds)
    final_result.to_csv(result_filename, index=False)
    return final_result

# retrieve_result_by_pagination(endpoint="https://rdf.insee.fr/sparql", query_gen=get_insee_sparql_query, result_filename="insee_data_all.csv", query_limit=1000)
retrieve_result_by_pagination(endpoint="https://query.wikidata.org/sparql", query_gen=get_wikidata_sparql_query, result_filename=os.path.join("data", "wikidata_data_all.csv"), query_limit=1000)

