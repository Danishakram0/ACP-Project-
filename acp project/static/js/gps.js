// Map initialization and geolocation logic
let map;
let routingControl;
let userLat = 51.505;
let userLon = -0.09;

document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('map')) {
        initMap();
    }
});

function initMap() {
    map = L.map('map').setView([userLat, userLon], 13);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; OpenStreetMap'
    }).addTo(map);
}

function getUserLocation() {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            (position) => {
                userLat = position.coords.latitude;
                userLon = position.coords.longitude;
                map.setView([userLat, userLon], 14);
                L.marker([userLat, userLon]).addTo(map).bindPopup("You are here.").openPopup();
                document.getElementById('start-location').value = "Current Location";
            },
            (error) => {
                console.error("Error fetching location:", error);
                alert("Unable to retrieve your location.");
            }
        );
    } else {
        alert("Geolocation is not supported by this browser.");
    }
}

// Define colors for multiple routes
const routeColors = ['#00f2fe', '#9D4EDD', '#FF006E', '#3A86FF', '#FB5607'];

function calculateRoute() {
    const endLocation = document.getElementById('end-location').value;
    const vehicleSelect = document.getElementById('vehicle-select');
    const vehicleId = vehicleSelect.value;
    
    if (!endLocation) {
        alert("Please enter a destination.");
        return;
    }
    
    if (!vehicleId) {
        alert("Please select a vehicle.");
        return;
    }

    // Geocode destination (simple placeholder logic, normally use Nominatim API)
    // For demonstration, let's assume we just use a hardcoded destination coordinate if they type something
    // Or we can ask user to use coordinates.
    // Better: We fetch from Nominatim API
    fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${endLocation}`)
        .then(response => response.json())
        .then(data => {
            if (data && data.length > 0) {
                const destLat = parseFloat(data[0].lat);
                const destLon = parseFloat(data[0].lon);

                if (routingControl) {
                    map.removeControl(routingControl);
                }

                routingControl = L.Routing.control({
                    waypoints: [
                        L.latLng(userLat, userLon),
                        L.latLng(destLat, destLon)
                    ],
                    routeWhileDragging: true,
                    alternatives: true,
                    showAlternatives: true,
                    lineOptions: {
                        styles: [
                            [{color: routeColors[0], opacity: 0.8, weight: 6}],
                            [{color: routeColors[1], opacity: 0.6, weight: 5}],
                            [{color: routeColors[2], opacity: 0.6, weight: 5}],
                            [{color: routeColors[3], opacity: 0.6, weight: 5}],
                            [{color: routeColors[4], opacity: 0.6, weight: 5}]
                        ]
                    }
                }).addTo(map);

                routingControl.on('routesfound', function(e) {
                    const routes = e.routes;
                    const vehicleId = document.getElementById('vehicle-select').value;
                    
                    document.getElementById('route-info').style.display = 'block';
                    document.getElementById('routes-list').innerHTML = '';
                    
                    // Display all routes
                    routes.forEach((route, index) => {
                        const summary = route.summary;
                        const distKm = (summary.totalDistance / 1000).toFixed(2);
                        const timeMin = Math.round(summary.totalTime / 60);
                        const color = routeColors[index % routeColors.length];
                        const colorName = ['Cyan', 'Purple', 'Red', 'Blue', 'Orange'][index % 5];
                        
                        const routeDiv = document.createElement('div');
                        routeDiv.className = 'p-2 mb-2 rounded';
                        routeDiv.style.backgroundColor = index === 0 ? `${color}33` : `${color}15`;
                        routeDiv.style.cursor = 'pointer';
                        routeDiv.style.border = index === 0 ? `2px solid ${color}` : `1px solid ${color}`;
                        routeDiv.style.transition = 'all 0.3s ease';
                        routeDiv.setAttribute('data-route-index', index);
                        
                        routeDiv.innerHTML = `
                            <div class="d-flex justify-content-between align-items-center">
                                <div style="display: flex; align-items: center; gap: 10px;">
                                    <div style="width: 12px; height: 12px; border-radius: 50%; background-color: ${color};"></div>
                                    <div>
                                        <strong>Route ${index + 1} (${colorName})</strong><br>
                                        <small class="text-muted">${distKm} km | ${timeMin} min</small>
                                    </div>
                                </div>
                                ${index === 0 ? '<span class="badge bg-success">Fastest</span>' : ''}
                            </div>
                        `;
                        
                        routeDiv.onmouseover = function() {
                            this.style.backgroundColor = `${color}33`;
                            this.style.transform = 'scale(1.02)';
                            // Highlight route on map
                            highlightRouteOnMap(index);
                        };
                        
                        routeDiv.onmouseout = function() {
                            this.style.backgroundColor = index === 0 ? `${color}33` : `${color}15`;
                            this.style.transform = 'scale(1)';
                        };
                        
                        routeDiv.onclick = function() {
                            selectRoute(index, distKm, vehicleId, routes, color);
                        };
                        
                        document.getElementById('routes-list').appendChild(routeDiv);
                    });
                    
                    // Auto-select first route
                    selectRoute(0, (routes[0].summary.totalDistance / 1000).toFixed(2), vehicleId, routes, routeColors[0]);
                });
                
                function highlightRouteOnMap(routeIndex) {
                    // Update line styles when hovering over a route
                    const lineElements = document.querySelectorAll('.leaflet-routing-line');
                    if (lineElements && lineElements[routeIndex]) {
                        lineElements.forEach((line, idx) => {
                            if (idx === routeIndex) {
                                line.style.opacity = '1';
                                line.style.strokeWidth = '8px';
                            } else {
                                line.style.opacity = '0.4';
                            }
                        });
                    }
                }
                
                function selectRoute(routeIndex, distKm, vehicleId, routes, color) {
                    document.getElementById('dist-val').innerText = distKm;
                    
                    // Update UI to highlight selected route
                    const routeDivs = document.querySelectorAll('#routes-list > div');
                    routeDivs.forEach((div, idx) => {
                        const divColor = routeColors[idx % routeColors.length];
                        if (idx === routeIndex) {
                            div.style.backgroundColor = `${divColor}33`;
                            div.style.border = `2px solid ${divColor}`;
                        } else {
                            div.style.backgroundColor = `${divColor}15`;
                            div.style.border = `1px solid ${divColor}`;
                        }
                    });
                    
                    // Highlight route on map
                    highlightRouteOnMap(routeIndex);
                    
                    // Fetch fuel estimates with vehicle ID
                    fetch(`/api/calculate_fuel?distance=${distKm}&vehicle_id=${vehicleId}`)
                        .then(res => res.json())
                        .then(data => {
                            document.getElementById('fuel-val').innerText = data.estimated_fuel_liters.toFixed(2) + " (₨" + data.estimated_cost.toFixed(2) + ")";
                        });
                }
            } else {
                alert("Destination not found!");
            }
        });
}

// Attach to button
document.addEventListener('DOMContentLoaded', () => {
    const calcBtn = document.querySelector('button.w-100.btn-primary');
    if(calcBtn && document.getElementById('map')) {
        calcBtn.setAttribute('onclick', 'calculateRoute()');
        calcBtn.removeAttribute('type');
    }
});
