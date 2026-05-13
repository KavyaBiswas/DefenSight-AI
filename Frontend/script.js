const API_URL = "http://127.0.0.1:5000";

const statusElement = document.getElementById("status");
const threatCountElement = document.getElementById("threatCount");
const timestampElement = document.getElementById("timestamp");

const historyTable = document.getElementById("historyTable");

const alertSound = document.getElementById("alertSound");
let alarmPlayed = false;

const ctx = document.getElementById('signalChart').getContext('2d');

let signalData = [];
let labels = [];

const signalChart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: labels,
        datasets: [{
            label: 'Signal Activity',
            data: signalData,
            borderWidth: 2,
            borderColor: '#00ff99',
            tension: 0.3
        }]
    },
    options: {
        responsive: true,
        scales: {
            y: {
                beginAtZero: true
            }
        }
    }
});

async function getPrediction() {

    try {

        const response = await fetch(API_URL + "/predict");

        const data = await response.json();

        statusElement.innerText = data.status;
        threatCountElement.innerText = data.threat_count;
        timestampElement.innerText = data.timestamp;

        // Limit table rows
        if (historyTable.rows.length > 10) {
            historyTable.deleteRow(1);
        }

        // Add history row
        const row = historyTable.insertRow(-1);

        const timeCell = row.insertCell(0);
        const statusCell = row.insertCell(1);

        timeCell.innerText = data.timestamp;
        statusCell.innerText = data.status;

        // Status color
        if (data.status === "ANOMALY") {

            statusElement.style.color = "red";

            if(!alarmPlayed){
                alertSound.play();
                alarmPlayed = true;
            }

        } else {

            statusElement.style.color = "lime";
            alarmPlayed = false;

        }
        
        if(data.status === "ANOMALY"){
            signalData.push(90);
        }else{
            signalData.push(20);
        }

        labels.push(data.timestamp);

        if(signalData.length > 10){
            signalData.shift();
            labels.shift();
        }

signalChart.update();

    } catch(error) {

        console.log(error);

    }

}

async function uploadCSV() {

    const fileInput = document.getElementById("csvFile");

    if (!fileInput.files.length) {
        alert("Select CSV file first");
        return;
    }

    const file = fileInput.files[0];

    const formData = new FormData();

    formData.append("file", file);

    try {

        const response = await fetch(API_URL + "/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        alert(data.message);

    } catch(error) {

        console.log(error);

    }

}

function downloadReport() {

    window.open(API_URL + "/generate-report");

}

getPrediction();

setInterval(() => {
    getPrediction();
}, 5000);