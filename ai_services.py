def get_health_prediction(
    glucose,
    haemoglobin,
    cholesterol
):

    if glucose > 140:
        return "High glucose level. Risk of diabetes."

    elif cholesterol > 240:
        return "High cholesterol level. Cardiovascular risk."

    elif haemoglobin < 12:
        return "Low haemoglobin. Possible anemia."

    else:
        return "Blood parameters appear within normal range."