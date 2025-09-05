import app.core.nfe_utils as nfe_utils
from app.core.nfe_constants import DATA_GUIDE

from app.processors.nlp_processor import nlp_extract_data, get_summary_fields
from app.processors.llm_processor import gemini_extract_data
from app.logger import log_event

def merge_dicts(data1 = {}, data2 = {}):
    return data1 | data2

def to_json(data):
    newJson = {}

    for v in DATA_GUIDE.values():
        if (not data.get(v) or data[v]["Output"] == ""):
            continue
        
        newJson[v] = data[v]["Output"]

    return newJson

def format_json(json):
    result = {}
    for v in DATA_GUIDE.values():
        if (not json.get(v)):
            result[v] = "None"
            continue
        
        masked = nfe_utils.apply_mask(v, json[v])
        result[v] = "None" if (len(masked) == 0) else masked

    return result

def extract_nfe_data(json):
    nlp_result = to_json(nlp_extract_data(json))
    log_event(f"Dados obtidos pelo NLP: \n{nlp_result}")

    if (len(nlp_result) < 9):
        log_event("Usando LLM para tentar obter os campos faltando.")
        blocks = get_summary_fields(json)
        gemini_err, gemini_result = gemini_extract_data(blocks)

        if (not gemini_err):
            log_event(f"Dados obtidos pelo LLM: \n{gemini_result}")
            merged = merge_dicts(gemini_result, nlp_result)
            final_result = format_json(merged)
        else:
            log_event("Não foi possível utilizar o LLM, retornando o resultado obtido pelo NLP")
            final_result = format_json(gemini_result)
    else:
        final_result = format_json(nlp_result)

    return final_result
