document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const videoStream = document.getElementById('video-stream');
    const cameraLabel = document.getElementById('current-camera-label');
    const camButtons = document.querySelectorAll('.cam-btn');
    
    const statTotal = document.getElementById('stat-total');
    const statAvailable = document.getElementById('stat-available');
    const statOccupied = document.getElementById('stat-occupied');
    const statRate = document.getElementById('stat-rate');
    
    // Camera-specific table cells
    const tableCells = {
        1: {
            total: document.getElementById('c1-total'),
            available: document.getElementById('c1-available'),
            occupied: document.getElementById('c1-occupied'),
            usage: document.getElementById('c1-usage')
        },
        2: {
            total: document.getElementById('c2-total'),
            available: document.getElementById('c2-available'),
            occupied: document.getElementById('c2-occupied'),
            usage: document.getElementById('c2-usage')
        },
        3: {
            total: document.getElementById('c3-total'),
            available: document.getElementById('c3-available'),
            occupied: document.getElementById('c3-occupied'),
            usage: document.getElementById('c3-usage')
        }
    };

    // Camera Selection
    camButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            // Remove active class from all buttons
            camButtons.forEach(b => b.classList.remove('active'));
            
            // Add active class to clicked button
            btn.classList.add('active');
            
            const camId = btn.getAttribute('data-cam');
            
            // Update video source and label
            videoStream.src = `/video_feed/${camId}`;
            cameraLabel.textContent = `Camera ${camId} Feed`;
        });
    });

    // Fetch and Update Stats
    async function updateStats() {
        try {
            const response = await fetch('/api/stats');
            const data = await response.json();
            
            // Update Overview Cards
            statTotal.textContent = data.summary.total;
            statAvailable.textContent = data.summary.available;
            statOccupied.textContent = data.summary.occupied;
            statRate.textContent = `${data.summary.rate}%`;
            
            // Update Table Rows
            for (let camId = 1; camId <= 3; camId++) {
                if (data[camId]) {
                    const camData = data[camId];
                    const cells = tableCells[camId];
                    
                    cells.total.textContent = camData.total;
                    cells.available.textContent = camData.available;
                    cells.occupied.textContent = camData.occupied;
                    
                    const rate = camData.total > 0 ? roundTo((camData.occupied / camData.total * 100), 1) : 0;
                    cells.usage.textContent = `${rate}%`;
                }
            }
        } catch (error) {
            console.error('Error fetching statistics:', error);
        }
    }

    function roundTo(value, decimals) {
        return Number(Math.round(value + 'e' + decimals) + 'e-' + decimals);
    }

    // Interval updates
    updateStats();
    setInterval(updateStats, 2000);   // Update statistics every 2 seconds
});
