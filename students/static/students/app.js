const timerDisplay = document.querySelector("#timer-display");
const timerPanel = document.querySelector(".timer");
let timerSeconds = timerPanel ? Number(timerPanel.dataset.minutes) * 60 : 0;
const timerInitial = timerSeconds;
let timerId = null;

function renderTimer() {
    if (!timerDisplay) return;
    const minutes = String(Math.floor(timerSeconds / 60)).padStart(2, "0");
    const seconds = String(timerSeconds % 60).padStart(2, "0");
    timerDisplay.textContent = `${minutes}:${seconds}`;
}

document.querySelectorAll("[data-timer]").forEach((button) => {
    button.addEventListener("click", () => {
        const action = button.dataset.timer;
        if (action === "start" && !timerId) {
            timerId = window.setInterval(() => {
                timerSeconds = Math.max(0, timerSeconds - 1);
                renderTimer();
                if (timerSeconds === 0) {
                    window.clearInterval(timerId);
                    timerId = null;
                }
            }, 1000);
        }
        if (action === "pause") {
            window.clearInterval(timerId);
            timerId = null;
        }
        if (action === "reset") {
            window.clearInterval(timerId);
            timerId = null;
            timerSeconds = timerInitial;
            renderTimer();
        }
    });
});

const taskForm = document.querySelector("#task-form");
const taskInput = document.querySelector("#task-input");
const taskList = document.querySelector("#task-list");
const taskStorageKey = "peerconnect-study-tasks";

function getTasks() {
    try {
        return JSON.parse(localStorage.getItem(taskStorageKey)) || [];
    } catch {
        return [];
    }
}

function saveTasks(tasks) {
    localStorage.setItem(taskStorageKey, JSON.stringify(tasks));
}

function renderTasks() {
    if (!taskList) return;
    taskList.innerHTML = "";
    getTasks().forEach((task, index) => {
        const item = document.createElement("li");
        const text = document.createElement("span");
        const remove = document.createElement("button");
        text.textContent = task;
        remove.type = "button";
        remove.textContent = "Done";
        remove.addEventListener("click", () => {
            const tasks = getTasks();
            tasks.splice(index, 1);
            saveTasks(tasks);
            renderTasks();
        });
        item.append(text, remove);
        taskList.appendChild(item);
    });
}

if (taskForm) {
    taskForm.addEventListener("submit", (event) => {
        event.preventDefault();
        const value = taskInput.value.trim();
        if (!value) return;
        saveTasks([...getTasks(), value]);
        taskInput.value = "";
        renderTasks();
    });
    renderTasks();
}
