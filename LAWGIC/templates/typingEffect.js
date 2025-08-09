function displayAnswer() {
    const text = "This is where the category of the uploaded document will be displayed. The content will be revealed as if typing...";
    let index = 0;
    const typingArea = document.getElementById("typing-area");
    typingArea.innerHTML = ""; // Clear previous content

    function type() {
        if (index < text.length) {
            typingArea.innerHTML += text[index];
            index++;
            setTimeout(type, 50); // Adjust the speed of typing
        }
    }

    type();
}
