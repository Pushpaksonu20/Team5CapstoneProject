const API_BASE_URL = 'http://127.0.0.1:8000/api';

export const apiFetch = async (endpoint: string, options: RequestInit = {}) => {
    const token = localStorage.getItem('token');

    const headers = {
        'Content-Type': 'application/json',
        ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
        ...options.headers,
    };

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers,
    });

    if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        
        // Handle DRF field errors (e.g. { "username": ["This field is required."] })
        let errorMessage = errorData.error || errorData.detail || errorData.message;
        
        if (!errorMessage && typeof errorData === 'object') {
            // Join first error of each field
            const fieldErrors = Object.entries(errorData)
                .map(([key, value]) => {
                     if (Array.isArray(value)) return `${key}: ${value[0]}`;
                     return `${key}: ${value}`;
                })
                .join(', ');
            
            if (fieldErrors) errorMessage = fieldErrors;
        }

        throw new Error(errorMessage || 'API request failed');
    }

    return response.json();
};
