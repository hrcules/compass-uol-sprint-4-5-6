from flask import Flask, request, jsonify

from app.services.s3_service import upload_to_s3, move_to_payment_folder
from app.services.textract_service import textract_analyze_image
from app.logger import log_event
from app.core.nfe_extraction_pipeline import extract_nfe_data

app = Flask(__name__)

@app.route("/v1/invoice", methods=["POST"])
def handle_invoice():
    if "file" not in request.files:
        return jsonify({"error": "Nenhum arquivo enviado"}), 400

    file = request.files["file"]
    filename = file.filename

    try:
        s3_url = upload_to_s3(file, filename)
        log_event(f"Arquivo {filename} enviado para o S3: {s3_url}")
        
        textract_response = textract_analyze_image(filename)

        extraction_result = extract_nfe_data(textract_response)

        forma_pgto = extraction_result.get("forma_pgto")
        move_to_payment_folder(filename, forma_pgto)
        log_event(f"Nota {filename} movida com base na forma de pagamento.")

        return extraction_result, 200

    except Exception as e:
        log_event(f"ERRO CRÍTICO no processamento de {filename}: {str(e)}")
        return jsonify({"error": f"Ocorreu um erro interno no servidor: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)