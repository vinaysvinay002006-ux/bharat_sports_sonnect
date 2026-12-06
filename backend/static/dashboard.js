function copyAthleteID() {

    const athleteID = document.getElementById("athleteID").innerText.trim();

    navigator.clipboard.writeText(athleteID)
        .then(() => {
            alert("Athlete ID copied successfully: " + athleteID);
        })
        .catch(() => {
            alert("Unable to copy ID. Please copy it manually.");
        });

}