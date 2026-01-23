import axios, { type AxiosInstance, type InternalAxiosRequestConfig } from 'axios';

// Determine API base URL: use localhost on server-side, external IP on client-side
const getApiBaseUrl = () => {
  // Check if we're running on server-side (Node.js) or client-side (browser)
  if (typeof window === 'undefined') {
    // Server-side: use localhost to avoid hairpin NAT issues
    return 'http://localhost:8000/api';
  }
  // Client-side: use environment variable or default
  return import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';
};

// Create axios instance with default config
const apiClient: AxiosInstance = axios.create({
  baseURL: getApiBaseUrl(),
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 120000, // Increased to 120 seconds for slow networks
});

console.log('API Base URL:', getApiBaseUrl());

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    // Check if localStorage is available (may not exist in some Lynx environments)
    if (typeof localStorage !== 'undefined') {
      const token = localStorage.getItem('authToken');
      
      if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      if (typeof localStorage !== 'undefined') {
        localStorage.removeItem('authToken');
      }
      // Optionally redirect to login or dispatch an event
    }
    
    return Promise.reject(error);
  }
);  
    return Promise.reject(error);
  }
);

export default apiClient;
