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

    // The backend expects simple field names without aliases
    const payload = {
        "temperature": data["Temperature(F)"],
        "wind_chill": data["Wind_Chill(F)"],
        "humidity": data["Humidity(%)"],
        "pressure": data["Pressure(in)"],
        "visibility": data["Visibility(mi)"],
        "wind_speed": data["Wind_Speed(mph)"],
        "precipitation": data["Precipitation(in)"],
        "amenity": data["Amenity"],
        "bump": data["Bump"],
        "crossing": data["Crossing"],
        "give_way": data["Give_Way"],
        "junction": data["Junction"],
        "no_exit": data["No_Exit"],
        "railway": data["Railway"],
        "roundabout": data["Roundabout"],
        "station": data["Station"],
        "stop": data["Stop"],
        "traffic_calming": data["Traffic_Calming"],
        "traffic_signal": data["Traffic_Signal"],
        "hour": parseInt(data["Hour"]),
        "day_of_week": parseInt(data["Day_of_Week"])
    };

    return payload;
}

function resetForm() {
    form.reset();
    clearResult();
}
