/**
 * AutoBrake System Dashboard Logic (WebSocket Version)
 * Connects to the Python FastAPI backend to receive live OpenCV telemetry and ESP32 data.
 */

document.addEventListener("DOMContentLoaded", () => {
    
    // DOM Elements
    const statusCard = document.getElementById("card-status");
    const statusIcon = document.getElementById("icon-status");
    const statusText = document.getElementById("text-status");
    const targetBox = document.getElementById("target-box");
    const targetLabel = document.getElementById("target-label");
    const thumbnailsTray = document.getElementById("thumbnails-tray");
    const cameraContainer = document.querySelector(".camera-feed-container");
    
    // Simulation Elements
    const simLines = document.querySelector(".sim-lines");
    const simBrakeLight = document.getElementById("sim-brake-light");
    const simCar = document.getElementById("sim-car");
    const simObstacle = document.getElementById("sim-obstacle");
    
    let lastDetectionTime = 0;
    const detectionCooldown = 2000;

    // Create the image element for the live stream
    let streamImg = document.getElementById("live-stream");
    if (!streamImg) {
        streamImg = document.createElement("img");
        streamImg.id = "live-stream";
        streamImg.style.width = "100%";
        streamImg.style.height = "100%";
        streamImg.style.objectFit = "cover";
        streamImg.style.position = "absolute";
        streamImg.style.top = "0";
        streamImg.style.left = "0";
        streamImg.style.zIndex = "1";
        
        // Hide the placeholder text when stream connects
        const placeholder = document.querySelector(".placeholder-stream");
        if(placeholder) placeholder.style.display = "none";
        
        cameraContainer.appendChild(streamImg);
    }



    let isBrakingState = false;

    // Connect to WebSocket Backend
    const WS_URL = "ws://localhost:8001/ws";
    let ws;

    function connectWebSocket() {
        console.log(`Connecting to WebSocket at ${WS_URL}...`);
        ws = new WebSocket(WS_URL);

        ws.onopen = () => {
            console.log("WebSocket connected. Receiving live telemetry.");
            document.querySelector(".status").innerText = "Stream Active";
            document.querySelector(".status").classList.add("online");
        };

        ws.onmessage = (event) => {
            try {
                const payload = JSON.parse(event.data);
                
                if (payload.type === "telemetry") {
                    updateDashboard(payload.data);
                }
            } catch (e) {
                console.error("Error parsing WebSocket data:", e);
            }
        };

        ws.onclose = () => {
            console.warn("WebSocket disconnected. Retrying in 3 seconds...");
            document.querySelector(".status").innerText = "Connection Lost";
            document.querySelector(".status").classList.remove("online");
            document.querySelector(".status").style.color = "var(--danger-accent)";
            
            setTimeout(connectWebSocket, 3000);
        };

        ws.onerror = (err) => {
            console.error("WebSocket error:", err);
            ws.close();
        };
    }

    function updateDashboard(data) {
        // Update Video Feed
        if (data.videoFrame) {
            streamImg.src = data.videoFrame;
            document.querySelector(".placeholder-stream").style.display = "none";
        }



        // Handle Danger/Braking State
        // --- NEW STATUS-BASED LOGIC ---
        if (data.status === "CRITICAL") {
            if (!isBrakingState) {
                triggerAutoBrake(data.visionAlert);
            }
        }
        else if (data.status === "WARNING") {
            isBrakingState = false;

            statusCard.classList.remove("danger");
            statusCard.classList.add("warning");

            statusIcon.className = "fa-solid fa-triangle-exclamation";
            statusText.innerText = "WARNING";
        }
        else {
            resetSimulation();
        }
        


        // Jitter the target box if bounding box processing detected an object
        // The real backend renders the RED BOX on the OpenCV image stream itself,
        // but this adds an extra UI layer effect.
        if (data.visionAlert && data.detectedObjects && data.detectedObjects.length > 0) {
            targetBox.classList.remove("hidden");
            const currentTop = parseInt(targetBox.style.top || 30);
            const currentLeft = parseInt(targetBox.style.left || 40);
            targetBox.style.top = `${currentTop + (Math.random() - 0.5) * 5}%`;
            targetBox.style.left = `${currentLeft + (Math.random() - 0.5) * 5}%`;
            
            // Find highest confidence object
            const primaryObj = data.detectedObjects.reduce((max, obj) => obj.confidence > max.confidence ? obj : max, data.detectedObjects[0]);
            targetLabel.innerText = `${primaryObj.label} (${primaryObj.confidence}%)`;

            // Save thumbnail if cooled down
            const now = Date.now();
            if (now - lastDetectionTime > detectionCooldown) {
                lastDetectionTime = now;
                addThumbnail(data.videoFrame, primaryObj.label);
            }
        } else {
            targetBox.classList.add("hidden");
        }
    }

    function addThumbnail(imgSrc, labelText) {
        if (!thumbnailsTray) return;
        const thumb = document.createElement("div");
        thumb.className = "thumbnail-item";
        
        const img = document.createElement("img");
        img.src = imgSrc;
        
        const label = document.createElement("div");
        label.className = "thumbnail-label";
        label.innerText = labelText;
        
        thumb.appendChild(img);
        thumb.appendChild(label);
        
        // prepend to show latest first
        thumbnailsTray.insertBefore(thumb, thumbnailsTray.firstChild);
        
        // Limit to 5 max
        if (thumbnailsTray.children.length > 5) {
            thumbnailsTray.removeChild(thumbnailsTray.lastChild);
        }
    }

    function triggerAutoBrake(isVisionAlert) {
        isBrakingState = true;
        
        // UI Updates for UI Danger State
        statusCard.classList.remove("safe");
        statusCard.classList.add("danger");
        
        statusIcon.className = "fa-solid fa-triangle-exclamation";
        statusText.innerText = "BRAKING";
        
        if (isVisionAlert) {
            console.warn("CRITICAL: Vision Obstacle detected. AutoBrake engaged.");
        } else {
            console.warn("CRITICAL: Proximity Danger. AutoBrake engaged.");
        }
    }

    function resetSimulation() {
        isBrakingState = false;
        
        statusCard.classList.remove("danger");
        statusCard.classList.add("safe");
        
        statusIcon.className = "fa-solid fa-shield-check";
        statusText.innerText = "CLEAR";
        targetBox.classList.add("hidden");
        
        console.log("INFO: Path clear. Resuming normal operations.");
    }

    // Initialize connection
    connectWebSocket();

    // Standalone Animation Loop for Dashboard Simulation
    let simState = {
        speed: 20,
        maxSpeed: 20,
        obstacleDistance: 500,
        braking: false,
        pauseTimer: 0
    };

    function runAnimationLoop() {
        if (!simCar) return; // safety

        // Update physics
        if (simState.pauseTimer > 0) {
            simState.pauseTimer -= 16;
            if (simState.pauseTimer <= 0) {
                // Reset obstacle
                simState.obstacleDistance = 500 + Math.random() * 200;
                simState.speed = simState.maxSpeed;
                simState.braking = false;
                
                // Randomize obstacle symbol
                const icons = ["fa-person", "fa-car", "fa-box", "fa-motorcycle", "fa-dog"];
                simObstacle.innerHTML = `<i class="fa-solid ${icons[Math.floor(Math.random() * icons.length)]}"></i>`;
            }
        } else {
            // Car is moving
            simState.obstacleDistance -= simState.speed * 0.15;
            
            // Braking trigger
            if (simState.obstacleDistance < 120) {
                simState.braking = true;
                simState.speed -= 0.6;
                if (simState.speed < 0) simState.speed = 0;
            }
            
            // Full stop trigger
            if (simState.speed === 0) {
                simState.pauseTimer = 1500; // wait 1.5s
            }
        }
        
        // Render
        if (simState.braking) {
            simBrakeLight.classList.remove("hidden");
            if (simState.speed > 0) {
                simCar.style.transform = "rotate(-2deg) translateY(2px)";
            } else {
                simCar.style.transform = "rotate(0deg) translateY(0)";
            }
        } else {
            simBrakeLight.classList.add("hidden");
            simCar.style.transform = "rotate(0deg) translateY(0)";
        }
        
        if (simState.speed <= 0) {
            simLines.classList.add("paused");
        } else {
            simLines.classList.remove("paused");
            simLines.style.animationDuration = `${20 / Math.max(0.1, simState.speed)}s`;
        }
        
        let rightPct = 85 - (simState.obstacleDistance / 500) * 105;
        if (rightPct < -20) rightPct = -20;
        simObstacle.style.right = `${rightPct}%`;
        
        requestAnimationFrame(runAnimationLoop);
    }
    
    // Start animation loop
    requestAnimationFrame(runAnimationLoop);

    // Smooth scrolling for navigation links
    document.querySelectorAll('.nav-links a, .hero-cta a').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            if(targetId.startsWith('#')) {
                const targetElement = document.querySelector(targetId);
                if (targetElement) {
                    targetElement.scrollIntoView({ behavior: 'smooth' });
                }
                
                // Update active link
                document.querySelectorAll('.nav-links a').forEach(a => a.classList.remove('active'));
                if (this.classList.contains('nav-btn')) return; // skip for button
                this.classList.add('active');
            }
        });
    });

    // Simple scroll spy to update active link
    window.addEventListener('scroll', () => {
        const sections = document.querySelectorAll('header, section');
        const scrollPos = window.scrollY + 200;

        sections.forEach(section => {
            if (scrollPos >= section.offsetTop && scrollPos < (section.offsetTop + section.offsetHeight)) {
                const currentId = section.getAttribute('id');
                document.querySelectorAll('.nav-links a').forEach(a => {
                    a.classList.remove('active');
                    if (a.getAttribute('href') === `#${currentId}`) {
                        a.classList.add('active');
                    }
                });
            }
        });
    });

});
