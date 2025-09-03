from app.core import nfe_utils
from app.core.nfe_constants import DATA_GUIDE
from app.processors import nlp_processor, llm_processor

def mergeDicts(data1 = {}, data2 = {}):
    return data1 | data2

def toJson(data):
    newJson = {}

    for v in DATA_GUIDE.values():
        if (not data.get(v) or data[v]["Output"] == ""):
            continue
        
        newJson[v] = data[v]["Output"]

    return newJson

def formatJson(json):
    result = {}
    for v in DATA_GUIDE.values():
        if (not json.get(v)):
            result[v] = "None"
            continue
        
        masked = nfe_utils.applyMask(v, json[v])
        result[v] = "None" if (len(masked) == 0) else masked

    return result

def extractNFEData(json):
    NLPResult = toJson(nlp_processor.analyzeJson(json))
    print(f"Dados obtidos pelo NLP: \n{NLPResult}")

    if (len(NLPResult) < 9):
        print("** Detectado campos não identificados, usando LLM para tentar completar. **")
        blocks = nlp_processor.getSummaryFields(json)
        finetuneErr, finetuneResult = llm_processor.titanFineTune(blocks)

        if (not finetuneErr):
            print(f"Dados obtidos pelo LLM: \n{finetuneResult}")
            merged = mergeDicts(finetuneResult, NLPResult)
            finalResult = formatJson(merged)
        else:
            print("Não foi possível utilizar o LLM, retornando o resultado obtido pela NLP")
            finalResult = formatJson(NLPResult)
    else:
        finalResult = formatJson(NLPResult)

    return finalResult
