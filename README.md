
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PDF Chatbot</title>

<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>

<style>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    font-family: Arial, sans-serif;
}

body {
    background: #eef2f7;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
}

.container {
    width: 650px;
    background: white;
    border-radius: 15px;
    padding: 25px;
    box-shadow: 0 5px 20px #0002;
}

h1 {
    text-align: center;
    color: #2563eb;
    margin-bottom: 20px;
}

.upload {
    background: #eff6ff;
    padding: 20px;
    text-align: center;
    border: 2px dashed #2563eb;
    border-radius: 10px;
    margin-bottom: 20px;
}

input[type="file"] {
    margin-top: 15px;
}

#status {
    margin-top: 10px;
    color: green;
}

.chatbox {
    height: 300px;
    overflow-y: auto;
    border: 1px solid #ddd;
    padding: 15px;
    margin-bottom: 15px;
    border-radius: 10px;
}

.message {
    padding: 12px;
    margin-bottom: 10px;
    border-radius: 10px;
    max-width: 85%;
}

.user {
    background: #dbeafe;
    margin-left: auto;
}

.bot {
    background: #f1f5f9;
}

.input-area {
    display: flex;
    gap: 10px;
}

input[type="text"] {
    flex: 1;
    padding: 12px;
    border: 1px solid #ccc;
    border-radius: 8px;
}

button {
    background: #2563eb;
    color: white;
    border: none;
    padding: 12px 20px;
    border-radius: 8px;
    cursor: pointer;
}

button:hover {
    background: #1d4ed8;
}
</style>
</head>

<body>

<div class="container">

<h1>📄 PDF Chatbot</h1>

<div class="upload">
<h3>Upload Your PDF</h3>
<input type="file" id="pdfFile" accept=".pdf">
<p id="status">No PDF uploaded</p>
</div>

<div class="chatbox" id="chatbox">
<div class="message bot">
Hello! Upload a PDF and ask me questions.
</div>
</div>

<div class="input-area">
<input type="text" id="question"
placeholder="Ask something about PDF...">
<button onclick="sendMessage()">Send</button>
</div>

</div>

<script>

pdfjsLib.GlobalWorkerOptions.workerSrc =
'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';

let pdfText = "";

document.getElementById("pdfFile").addEventListener("change", async function(event) {

    const file = event.target.files[0];

    if (!file) return;

    document.getElementById("status").innerText = "Reading PDF...";

    try {
        const buffer = await file.arrayBuffer();

        const pdf = await pdfjsLib.getDocument({
            data: buffer
        }).promise;

        pdfText = "";

        for (let i = 1; i <= pdf.numPages; i++) {
            const page = await pdf.getPage(i);
            const content = await page.getTextContent();

            pdfText += content.items
                .map(item => item.str)
                .join(" ") + "\n";
        }

        document.getElementById("status").innerText =
            "PDF uploaded successfully!";

        addMessage("PDF uploaded successfully. Ask your questions!", "bot");

    } catch (error) {
        document.getElementById("status").innerText =
            "Error reading PDF.";
    }

});

function addMessage(text, type) {

    const chatbox = document.getElementById("chatbox");

    const message = document.createElement("div");

    message.className = "message " + type;
    message.textContent = text;

    chatbox.appendChild(message);

    chatbox.scrollTop = chatbox.scrollHeight;

}

function sendMessage() {

    const input = document.getElementById("question");

    const question = input.value.trim();

    if (!question) return;

    if (!pdfText) {
        addMessage("Please upload a PDF first.", "bot");
        return;
    }

    addMessage(question, "user");

    input.value = "";

    const words = question.toLowerCase()
        .split(/\s+/)
        .filter(word => word.length > 2);

    const sentences = pdfText.match(/[^.!?\n]+[.!?]?/g) || [];

    const results = sentences
        .map(sentence => ({
            sentence,
            score: words.filter(word =>
                sentence.toLowerCase().includes(word)
            ).length
        }))
        .filter(item => item.score > 0)
        .sort((a, b) => b.score - a.score)
        .slice(0, 5);

    if (results.length > 0) {

        const answer = results
            .map(item => item.sentence.trim())
            .join(" ");

        addMessage(answer, "bot");

    } else {

        addMessage(
            "Sorry, this information was not found in the PDF.",
            "bot"
        );

    }

}

document.getElementById("question").addEventListener("keypress", function(event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});

</script>

</body>
</html>
