from pandas import DataFrame
import pandas
from  pycorese.api import CoreseAPI

corese = CoreseAPI()
corese.loadCorese()

def get_wikidata_sparql_query(query_limit = 1000, query_offset = 0):
    return f"""PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX bd: <http://www.bigdata.com/rdf#>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
PREFIX psv: <http://www.wikidata.org/prop/statement/value/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX wikibase: <http://wikiba.se/ontology#>
SELECT * WHERE {{
  SERVICE <https://query.wikidata.org/sparql> {{
            {{
        SELECT DISTINCT ?insee ?pop ?area ?popDate WHERE {{
                    ?item p:P31 ?statement0.
                    ?statement0 (ps:P31/(wdt:P279*)) wd:Q3266850. # Type: Commune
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
                LIMIT {query_limit}
                OFFSET {query_offset}
                }}
            }}
        }}
"""

def get_insee_sparql_query(query_limit = 1000, query_offset = 0):
    return f"""PREFIX idemo:<http://rdf.insee.fr/def/demo#>
    PREFIX igeo:<http://rdf.insee.fr/def/geo#>
    PREFIX owl:<http://www.w3.org/2002/07/owl#>
    SELECT * WHERE {{
        SERVICE <http://rdf.insee.fr/sparql/> {{
            SELECT DISTINCT ?insee ?popTotale ?date WHERE {{
                    ?commune igeo:codeINSEE ?insee.
                    ?commune owl:sameAs ?communeAlias .
                    ?communeAlias idemo:population ?popLeg .
                    ?popLeg idemo:populationTotale ?popTotale ; idemo:date ?date .
            }}
            LIMIT {query_limit}
            OFFSET {query_offset}
        }}
    }}
"""



def retrieve_result_by_pagination(query_gen, result_filename: str, query_limit = 1000) -> DataFrame:
    query_offset = 0

    data = """
    @prefix ex: <http://example.org/> .
    ex:John ex:hasFriend ex:Jane, ex:Jill.
    ex:Jane ex:age 25 .
    ex:Jill ex:age 40 .
    """

    graph = corese.loadRDF(data)

    query_string = query_gen(query_limit=query_limit, query_offset=query_offset)
    results: DataFrame = corese.sparqlSelect(graph, query=query_string, return_dataframe=True) # type: ignore
    final_result: DataFrame = results
    print(f"{len(final_result)} cities found.")

    while len(results) >= query_limit:
        query_offset = query_offset + query_limit
        query_string = query_gen(query_limit=query_limit, query_offset=query_offset)
        print(f"[{query_offset} - {query_offset + query_limit}]")
        results = corese.sparqlSelect(graph, query=query_string, return_dataframe=True) # type: ignore
        final_result = pandas.concat([final_result, results])
        print(f"{len(final_result)} cities found.")
    final_result.to_csv(result_filename, index=False)
    return final_result

# retrieve_result_by_pagination(query_gen=get_insee_sparql_query, result_filename="insee_data_all.csv", query_limit=1000)
retrieve_result_by_pagination(query_gen=get_wikidata_sparql_query, result_filename="wikidata_data_all.csv", query_limit=1000)

corese.unloadCorese()
