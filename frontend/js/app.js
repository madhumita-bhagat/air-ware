/**
 * AirAware Frontend Application
 * Main JavaScript file for API interactions and UI management
 */

// Configuration
const CONFIG = {
    API_BASE_URL: window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
        ? 'http://localhost:8000'
        : '/api', // For Docker deployment
    TIMEOUT: 15000 // 15 seconds
};

// AQI Health Impact Messages
const AQI_HEALTH_MESSAGES = {
    'Good': {
        icon: '😊',
        message: 'Air quality is satisfactory, and air pollution poses little or no risk. Perfect for outdoor activities!'
    },
    'Moderate': {
        icon: '😐',
        message: 'Air quality is acceptable. However, there may be a risk for some people, particularly those who are unusually sensitive to air pollution.'
    },
    'Unhealthy for Sensitive Groups': {
        icon: '😷',
        message: 'Members of sensitive groups may experience health effects. The general public is less likely to be affected. Consider reducing prolonged outdoor exertion.'
    },
    'Unhealthy': {
        icon: '🤒',
        message: 'Some members of the general public may experience health effects; members of sensitive groups may experience more serious health effects. Reduce outdoor activities.'
    },
    'Very Unhealthy': {
        icon: '🏥',
        message: 'Health alert: The risk of health effects is increased for everyone. Avoid prolonged outdoor exertion and stay indoors if possible.'
    },
    'Hazardous': {
        icon: '☠️',
        message: 'Health warning of emergency conditions: everyone is more likely to be affected. Avoid all outdoor activities and keep windows closed.'
    }
};

// DOM Elements
const elements = {
    tabBtns: document.querySelectorAll('.tab-btn'),
    tabContents: document.querySelectorAll('.tab-content'),
    getLocationBtn: document.getElementById('get-location-aqi'),
    locationResult: document.getElementById('location-result'),
    cityInput: document.getElementById('city-input'),
    searchCityBtn: document.getElementById('search-city-btn'),
    cityResult: document.getElementById('city-result'),
    cityChips: document.querySelectorAll('.city-chip'),
    loadingOverlay: document.getElementById('loading-overlay'),
    toast: document.getElementById('toast')
};

// Utility Functions
function showLoading() {
    elements.loadingOverlay.classList.remove('hidden');
}

function hideLoading() {
    elements.loadingOverlay.classList.add('hidden');
}

function showToast(message, type = 'info') {
    const toast = elements.toast;
    const icon = toast.querySelector('.toast-icon');
    const msg = toast.querySelector('.toast-message');

    // Set icon based on type
    if (type === 'error') {
        icon.textContent = '❌';
        toast.className = 'toast error';
    } else if (type === 'success') {
        icon.textContent = '✅';
        toast.className = 'toast success';
    } else {
        icon.textContent = 'ℹ️';
        toast.className = 'toast';
    }

    msg.textContent = message;
    toast.classList.add('show');

    // Auto-hide after 4 seconds
    setTimeout(() => {
        toast.classList.remove('show');
    }, 4000);
}

function getAQIClass(category) {
    const categoryMap = {
        'Good': 'aqi-good',
        'Moderate': 'aqi-moderate',
        'Unhealthy for Sensitive Groups': 'aqi-unhealthy-sensitive',
        'Unhealthy': 'aqi-unhealthy',
        'Very Unhealthy': 'aqi-very-unhealthy',
        'Hazardous': 'aqi-hazardous'
    };
    return categoryMap[category] || 'aqi-moderate';
}

function formatCoordinate(value, type) {
    const direction = type === 'lat'
        ? (value >= 0 ? 'N' : 'S')
        : (value >= 0 ? 'E' : 'W');
    return `${Math.abs(value).toFixed(4)}° ${direction}`;
}

function createResultHTML(data) {
    const aqiClass = getAQIClass(data.aqi.category);
    const healthInfo = AQI_HEALTH_MESSAGES[data.aqi.category] || AQI_HEALTH_MESSAGES['Moderate'];

    return `
        <div class="aqi-result-card">
            <div class="aqi-header ${aqiClass}">
                <div class="aqi-value-container">
                    <div class="aqi-value ${aqiClass}">${data.aqi.value}</div>
                    <div class="aqi-category">${data.aqi.category}</div>
                    <div class="aqi-label">Air Quality Index</div>
                </div>
            </div>
            
            <div class="location-info">
                <div class="info-item">
                    <span class="info-icon">🏙️</span>
                    <div class="info-content">
                        <div class="info-label">City</div>
                        <div class="info-value">${data.location.city}</div>
                    </div>
                </div>
                
                <div class="info-item">
                    <span class="info-icon">📍</span>
                    <div class="info-content">
                        <div class="info-label">Region</div>
                        <div class="info-value">${data.location.region}</div>
                    </div>
                </div>
                
                <div class="info-item">
                    <span class="info-icon">🌍</span>
                    <div class="info-content">
                        <div class="info-label">Country</div>
                        <div class="info-value">${data.location.country}</div>
                    </div>
                </div>
                
                <div class="info-item">
                    <span class="info-icon">🧭</span>
                    <div class="info-content">
                        <div class="info-label">Coordinates</div>
                        <div class="info-value">${formatCoordinate(data.location.lat, 'lat')}, ${formatCoordinate(data.location.lon, 'lon')}</div>
                    </div>
                </div>
                
                ${data.ip !== 'N/A' ? `
                <div class="info-item">
                    <span class="info-icon">🌐</span>
                    <div class="info-content">
                        <div class="info-label">IP Address</div>
                        <div class="info-value">${data.ip}</div>
                    </div>
                </div>
                ` : ''}
            </div>
            
            <div class="health-impact">
                <h3>${healthInfo.icon} Health Impact</h3>
                <p class="health-message">${healthInfo.message}</p>
            </div>
            
            <div class="source-footer">
                Data provided by ${data.source} • Updated just now
            </div>
        </div>
    `;
}

// API Functions
async function fetchWithTimeout(url, options = {}) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), CONFIG.TIMEOUT);

    try {
        const response = await fetch(url, {
            ...options,
            signal: controller.signal
        });
        clearTimeout(timeoutId);
        return response;
    } catch (error) {
        clearTimeout(timeoutId);
        throw error;
    }
}

async function getAQIForLocation() {
    showLoading();

    try {
        const response = await fetchWithTimeout(`${CONFIG.API_BASE_URL}/aqi`);

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to fetch AQI data');
        }

        const data = await response.json();
        elements.locationResult.innerHTML = createResultHTML(data);
        elements.locationResult.classList.remove('hidden');
        showToast('AQI data fetched successfully!', 'success');

    } catch (error) {
        console.error('Error fetching location AQI:', error);
        if (error.name === 'AbortError') {
            showToast('Request timed out. Please try again.', 'error');
        } else {
            showToast(error.message || 'Failed to fetch AQI data. Please try again.', 'error');
        }
    } finally {
        hideLoading();
    }
}

async function getAQIByCity(cityName) {
    if (!cityName || cityName.trim() === '') {
        showToast('Please enter a city name', 'error');
        return;
    }

    showLoading();

    try {
        const encodedCity = encodeURIComponent(cityName.trim());
        const response = await fetchWithTimeout(`${CONFIG.API_BASE_URL}/aqi/by-city?name=${encodedCity}`);

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to fetch AQI data');
        }

        const data = await response.json();
        elements.cityResult.innerHTML = createResultHTML(data);
        elements.cityResult.classList.remove('hidden');
        showToast(`AQI data for ${cityName} fetched successfully!`, 'success');

    } catch (error) {
        console.error('Error fetching city AQI:', error);
        if (error.name === 'AbortError') {
            showToast('Request timed out. Please try again.', 'error');
        } else {
            showToast(error.message || 'Failed to fetch AQI data. Please try again.', 'error');
        }
    } finally {
        hideLoading();
    }
}

// Event Handlers
function handleTabClick(e) {
    const clickedTab = e.currentTarget;
    const targetTab = clickedTab.dataset.tab;

    // Update tab buttons
    elements.tabBtns.forEach(btn => btn.classList.remove('active'));
    clickedTab.classList.add('active');

    // Update tab contents
    elements.tabContents.forEach(content => {
        content.classList.remove('active');
        if (content.id === `${targetTab}-tab`) {
            content.classList.add('active');
        }
    });
}

function handleCitySearch() {
    const cityName = elements.cityInput.value;
    getAQIByCity(cityName);
}

function handleCityChipClick(e) {
    const city = e.currentTarget.dataset.city;
    elements.cityInput.value = city;
    getAQIByCity(city);
}

function handleKeyPress(e) {
    if (e.key === 'Enter') {
        handleCitySearch();
    }
}

// Initialize Event Listeners
function initEventListeners() {
    // Tab navigation
    elements.tabBtns.forEach(btn => {
        btn.addEventListener('click', handleTabClick);
    });

    // Get location AQI button
    if (elements.getLocationBtn) {
        elements.getLocationBtn.addEventListener('click', getAQIForLocation);
    }

    // City search
    if (elements.searchCityBtn) {
        elements.searchCityBtn.addEventListener('click', handleCitySearch);
    }

    // City input enter key
    if (elements.cityInput) {
        elements.cityInput.addEventListener('keypress', handleKeyPress);
    }

    // Quick city chips
    elements.cityChips.forEach(chip => {
        chip.addEventListener('click', handleCityChipClick);
    });
}

// Check API Health
async function checkAPIHealth() {
    try {
        const response = await fetchWithTimeout(`${CONFIG.API_BASE_URL}/health`);
        if (response.ok) {
            console.log('✅ API is healthy');
            return true;
        }
    } catch (error) {
        console.warn('⚠️ API health check failed:', error.message);
    }
    return false;
}

// Initialize Application
async function init() {
    console.log('🌬️ AirAware Frontend Initializing...');

    // Initialize event listeners
    initEventListeners();

    // Check API health
    const isHealthy = await checkAPIHealth();
    if (!isHealthy) {
        showToast('API server may be unavailable. Some features might not work.', 'error');
    }

    console.log('✅ AirAware Frontend Ready');
}

// Start the application when DOM is ready
document.addEventListener('DOMContentLoaded', init);
