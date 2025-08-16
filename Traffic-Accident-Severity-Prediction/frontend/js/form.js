const form = document.getElementById('prediction-form');

function getFormData() {
    const formData = new FormData(form);
    const data = {};
    let isValid = true;

    // Basic validation and data type conversion
    for (let [name, value] of formData.entries()) {
        const input = form.elements[name];
        
        // Reset custom validity
        input.setCustomValidity('');

        if (input.required && !value) {
            input.setCustomValidity('This field is required.');
            isValid = false;
        }

        if (input.type === 'number') {
            if (value === '') {
                // Let required handle it, but don't parse empty string
                data[name] = null; 
            } else {
                data[name] = parseFloat(value);
                if (isNaN(data[name])) {
                    input.setCustomValidity('Please enter a valid number.');
                    isValid = false;
                }
            }
        } else if (input.type === 'checkbox') {
            // FormData only includes checked checkboxes, so we need to handle all
            data[name] = input.checked;
        } else {
            data[name] = value;
        }
    }
    
    // Manually add unchecked checkboxes since FormData omits them
    form.querySelectorAll('input[type="checkbox"]:not(:checked)').forEach(cb => {
        data[cb.name] = false;
    });

    if (!isValid) {
        form.reportValidity();
        return null;
    }

    // The backend schema uses aliases. We need to create the correct payload.
    const payload = {
        "Temperature(F)": data["Temperature(F)"],
        "Wind_Chill(F)": data["Wind_Chill(F)"],
        "Humidity(%)": data["Humidity(%)"],
        "Pressure(in)": data["Pressure(in)"],
        "Visibility(mi)": data["Visibility(mi)"],
        "Wind_Speed(mph)": data["Wind_Speed(mph)"],
        "Precipitation(in)": data["Precipitation(in)"],
        "Amenity": data["Amenity"],
        "Bump": data["Bump"],
        "Crossing": data["Crossing"],
        "Give_Way": data["Give_Way"],
        "Junction": data["Junction"],
        "No_Exit": data["No_Exit"],
        "Railway": data["Railway"],
        "Roundabout": data["Roundabout"],
        "Station": data["Station"],
        "Stop": data["Stop"],
        "Traffic_Calming": data["Traffic_Calming"],
        "Traffic_Signal": data["Traffic_Signal"],
        "Hour": parseInt(data["Hour"]),
        "Day_of_Week": parseInt(data["Day_of_Week"])
    };

    return payload;
}

function resetForm() {
    form.reset();
    clearResult();
}
