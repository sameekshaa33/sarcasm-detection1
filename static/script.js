// Create floating ash elements
function createFloatingAsh() {
    for (let i = 0; i < 5; i++) {
        let element = document.createElement("div");
        element.classList.add("floating-ash");
        element.style.left = `${Math.random() * 100}vw`;
        element.style.top = `${Math.random() * 100}vh`;
        element.style.animationDuration = `${Math.random() * 5 + 5}s`;
        document.body.appendChild(element);
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    createFloatingAsh();
    
    // Handle form submission if on predict page
    if (document.getElementById('predictionForm')) {
        document.getElementById('predictionForm').addEventListener('submit', function(e) {
            e.preventDefault();
            const formData = new FormData(this);
            
            fetch('/predict', {
                method: 'POST',
                body: formData
            })
            .then(response => response.text())
            .then(html => {
                document.open();
                document.write(html);
                document.close();
            })
            .catch(error => {
                console.error('Error:', error);
            });
        });
    }
});