// Main JavaScript for Stock Tracker app

// WebSocket connection management
class StockWebSocket {
    constructor(url) {
        this.url = url;
        this.socket = null;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        this.reconnectDelay = 3000; // 3 seconds
        this.connect();
    }
    
    connect() {
        this.socket = new WebSocket(this.url);
        
        this.socket.onopen = () => {
            console.log('WebSocket connected');
            document.getElementById('connection-status').style.display = 'none';
            this.reconnectAttempts = 0;
        };
        
        this.socket.onclose = (event) => {
            console.log('WebSocket disconnected', event);
            document.getElementById('connection-status').style.display = 'block';
            
            // Attempt to reconnect
            if (this.reconnectAttempts < this.maxReconnectAttempts) {
                this.reconnectAttempts++;
                setTimeout(() => this.connect(), this.reconnectDelay);
            } else {
                console.error('Max reconnect attempts reached');
            }
        };
        
        this.socket.onerror = (error) => {
            console.error('WebSocket error:', error);
        };
        
        this.socket.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                this.handleMessage(data);
            } catch (error) {
                console.error('Error parsing WebSocket message:', error);
            }
        };
    }
    
    handleMessage(data) {
        // Override this method in subclasses
        console.log('Received message:', data);
    }
    
    send(data) {
        if (this.socket && this.socket.readyState === WebSocket.OPEN) {
            this.socket.send(JSON.stringify(data));
        } else {
            console.error('WebSocket not connected');
        }
    }
    
    close() {
        if (this.socket) {
            this.socket.close();
        }
    }
}

// Helper functions
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function formatNumber(number, decimals = 2) {
    return Number(number).toFixed(decimals);
}

function formatCurrency(number, currency = '₹') {
    return `${currency}${formatNumber(number)}`;
}

function formatPercent(number) {
    return `${formatNumber(number)}%`;
}

function updateElementWithAnimation(element, newValue) {
    if (!element) return;
    
    // Store old value for comparison
    const oldValue = parseFloat(element.textContent.replace(/[^0-9.-]+/g, ''));
    const newValueNum = parseFloat(newValue.toString().replace(/[^0-9.-]+/g, ''));
    
    // Only animate if values are different
    if (!isNaN(oldValue) && !isNaN(newValueNum) && oldValue !== newValueNum) {
        // Add animation class based on value change
        element.classList.remove('highlight-up', 'highlight-down');
        
        if (newValueNum > oldValue) {
            element.classList.add('highlight-up');
        } else if (newValueNum < oldValue) {
            element.classList.add('highlight-down');
        }
        
        // Set new value
        element.textContent = newValue;
        
        // Remove animation class after animation completes
        setTimeout(() => {
            element.classList.remove('highlight-up', 'highlight-down');
        }, 1500); // Match this to CSS animation duration
    } else {
        // Just update the value without animation if they're the same
        element.textContent = newValue;
    }
}

function updateChangeColor(element, changeValue) {
    if (!element) return;
    
    // Remove existing classes
    element.classList.remove('positive', 'negative', 'neutral');
    
    // Add appropriate class based on value
    if (changeValue > 0) {
        element.classList.add('positive');
    } else if (changeValue < 0) {
        element.classList.add('negative');
    } else {
        element.classList.add('neutral');
    }
}

// Dark mode toggle
document.addEventListener('DOMContentLoaded', function() {
    const darkModeToggle = document.getElementById('dark-mode-toggle');
    if (darkModeToggle) {
        darkModeToggle.addEventListener('click', function() {
            document.body.classList.toggle('dark-mode');
            
            // Save preference to localStorage
            const isDarkMode = document.body.classList.contains('dark-mode');
            localStorage.setItem('darkMode', isDarkMode);
            
            // If user is logged in, save preference to server
            if (document.body.dataset.userAuthenticated === 'true') {
                fetch('/accounts/preferences/update/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-CSRFToken': getCookie('csrftoken')
                    },
                    body: `dark_mode=${isDarkMode}`
                })
                .then(response => response.json())
                .then(data => {
                    console.log('Preference saved:', data);
                })
                .catch(error => {
                    console.error('Error saving preference:', error);
                });
            }
        });
        
        // Check for saved preference
        const savedDarkMode = localStorage.getItem('darkMode');
        if (savedDarkMode === 'true') {
            document.body.classList.add('dark-mode');
        }
    }
});
