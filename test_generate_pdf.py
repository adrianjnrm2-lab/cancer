from reporting.pdf_report import generate_clinical_pdf
import os

def test_generate_clinical_pdf():
    # Define test data
    report_data = {
        "patient_id": "12345",
        "model_version": "1.0.0",
        "tumor_type": "Lung Cancer",
        "tumor_growth_prediction": "Stable",
        "prediction_bounds": "[0.2, 0.8]",
        "ai_confidence_score": 95,
        "feature_importance": [["Feature A", "High"], ["Feature B", "Medium"]],
        "treatment_effectiveness": [
            {
                "name": "Treatment X",
                "effectiveness_score": 85,
                "resistance_risk": "Low",
                "recommendation_summary": "Recommended"
            }
        ],
        "detected_mutations": "Mutation Y",
        "resistance_probability": "Low",
        "risk_category": "Moderate",
        "explainable_ai_summary": "This is a summary of the AI model's decisions."
    }

    # Define output path
    output_path = "test_outputs/clinical_report_test.pdf"

    # Generate the PDF
    generated_path = generate_clinical_pdf(report_data, output_path)

    # Check if the file was created
    assert os.path.exists(generated_path), "PDF was not generated."
    print(f"PDF successfully generated at: {generated_path}")

if __name__ == "__main__":
    test_generate_clinical_pdf()