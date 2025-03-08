// Get the timer element and quiz form
const timerElement = document.getElementById('timer').innerHTML;
console.log(timerElement)
const quizForm = document.getElementById('quizForm');

// Parse the quiz duration (HH:MM) passed from the backend
const [hours, minutes] = "{{ quiz.time_duration }}".split(':').map(Number);
let totalTimeRemaining = (hours * 3600) + (minutes * 60); // Convert to total seconds

// Update the timer every second
function updateTimer() {
    const hoursRemaining = Math.floor(totalTimeRemaining / 3600);
    const minutesRemaining = Math.floor((totalTimeRemaining % 3600) / 60);
    const secondsRemaining = totalTimeRemaining % 60;
    // If time is up, submit the quiz automatically
    if (totalTimeRemaining <= 0) {
        clearInterval(timerInterval);
        quizForm.submit(); // Auto-submit the quiz when time is up
    } else {
        totalTimeRemaining--; // Decrement the timer every second
    }
}

const timerInterval = setInterval(updateTimer, 1000);

// // Prevent page refresh/going back once the quiz has started
// history.pushState(null, document.title, location.href);
// window.addEventListener('popstate', function (event) {
//     history.pushState(null, document.title, location.href);
//     alert("You cannot go back once the quiz has started.");
// });

// // Warn user if they try to refresh
// window.onbeforeunload = function () {
//     return "Are you sure you want to refresh? Your quiz progress will be lost.";
// };

// // Disable right-click and keyboard shortcuts
// document.addEventListener('contextmenu', function (e) {
//     e.preventDefault();
//     alert("Right-click is disabled during the quiz.");
// });

// document.addEventListener('keydown', function (e) {
//     if (e.ctrlKey || e.key === 'F5' || e.key === 'F12') {
//         e.preventDefault();
//         alert("Keyboard shortcuts are disabled during the quiz.");
//     }
// });
