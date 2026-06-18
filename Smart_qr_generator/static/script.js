function updatePlaceholder() {
    let type = document.getElementById("type").value;
    let input = document.getElementById("inputData");
    
    if (type === "url") input.placeholder = "Enter URL (e.g., https://google.com)";
    else if (type === "text") input.placeholder = "Enter plain text";
    else if (type === "email") input.placeholder = "Enter email address";
    else if (type === "phone") input.placeholder = "Enter phone number (+91...)";
    else if (type === "wifi") input.placeholder = "Enter format: SSID,Password";
}

async function generateQR(){
    let type = document.getElementById("type").value;
    let input = document.getElementById("inputData").value.trim();
    let style = document.getElementById("qrStyle").value;
    let color = document.getElementById("qrColor").value;
    
    // એડવાન્સ ફીચર્સ માટેના નવા ઇનપુટ્સ
    let eyeStyle = document.getElementById("eyeStyle").value;
    let isGradient = document.getElementById("isGradient").checked;
    let color2 = document.getElementById("qrColor2").value;

    if(input === ""){
        alert("Please Enter Data");
        return;
    }

    let finalData = "";
    switch(type){
        case "url":
        case "text":
            finalData = input;
            break;
        case "email":
            finalData = "mailto:" + input;
            break;
        case "phone":
            finalData = "tel:" + input;
            break;
        case "wifi":
            let parts = input.split(",");
            if(parts.length >= 2) {
                finalData = `WIFI:S:${parts[0]};T:WPA;P:${parts[1]};;`;
            } else {
                finalData = `WIFI:S:${input};T:nopass;;`;
            }
            break;
    }

    // ડેટા બેકએન્ડ પર મોકલવા માટે FormData
    let formData = new FormData();
    formData.append("text", finalData);
    formData.append("color", color);
    formData.append("color2", color2);
    formData.append("style", style);
    formData.append("eyeStyle", eyeStyle);
    formData.append("isGradient", isGradient);
    
    let logoFile = document.getElementById("qrLogo").files[0];
    if(logoFile) {
        formData.append("logo", logoFile);
    }

    try {
        let btn = document.querySelector("button");
        btn.innerText = "Generating Advanced QR...";
        btn.disabled = true;

        const response = await fetch("/generate",{
            method: "POST",
            body: formData
        });

        const result = await response.json();

        btn.innerText = "Generate Advanced QR";
        btn.disabled = false;

        if(result.success){
            let qr = document.getElementById("qrImage");
            qr.src = result.image + "?t=" + new Date().getTime(); // કેશિંગ પ્રોબ્લેમ સોલ્યુશન
            qr.style.display = "block";

            let download = document.getElementById("downloadBtn");
            download.href = result.image;
            download.style.display = "inline-block";
        } else {
            alert("Error: " + result.message);
        }
    } catch (error) {
        console.error("Error:", error);
        alert("Something went wrong while generating QR code!");
    }
}