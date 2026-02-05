import { auth } from './auth';
import { Task, CreateTaskData, UpdateTaskData, ApiResponse, PaginatedResponse } from './types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

/**
 * Generic API request function that handles authentication
 */
async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  // Get the current session to retrieve the token
  const session = await auth.getSession();

  const headers = {
    'Content-Type': 'application/json',
    ...(session && session.token ? { 'Authorization': `Bearer ${session.token}` } : {}),
    ...options.headers,
  };

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ message: 'Network error' }));
    throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

/**
 * Task API functions
 */
export const taskApi = {
  /**
   * Get all tasks for the authenticated user
   */
  getTasks: async (params?: {
    page?: number;
    limit?: number;
    completed?: boolean;
  }): Promise<PaginatedResponse<Task>> => {
    const queryParams = new URLSearchParams();
    if (params?.page) queryParams.append('page', params.page.toString());
    if (params?.limit) queryParams.append('limit', params.limit.toString());
    if (params?.completed !== undefined) queryParams.append('completed', params.completed.toString());

    const queryString = queryParams.toString();
    const endpoint = `/api/tasks${queryString ? `?${queryString}` : ''}`;

    return apiRequest<PaginatedResponse<Task>>(endpoint, {
      method: 'GET',
    });
  },

  /**
   * Create a new task
   */
  createTask: async (taskData: CreateTaskData): Promise<Task> => {
    return apiRequest<Task>('/api/tasks', {
      method: 'POST',
      body: JSON.stringify(taskData),
    });
  },

  /**
   * Get a specific task by ID
   */
  getTaskById: async (id: string): Promise<Task> => {
    return apiRequest<Task>(`/api/tasks/${id}`, {
      method: 'GET',
    });
  },

  /**
   * Update a task completely
   */
  updateTask: async (id: string, taskData: UpdateTaskData): Promise<Task> => {
    return apiRequest<Task>(`/api/tasks/${id}`, {
      method: 'PUT',
      body: JSON.stringify(taskData),
    });
  },

  /**
   * Partially update a task
   */
  patchTask: async (id: string, taskData: UpdateTaskData): Promise<Task> => {
    return apiRequest<Task>(`/api/tasks/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(taskData),
    });
  },

  /**
   * Delete a task
   */
  deleteTask: async (id: string): Promise<void> => {
    await apiRequest(`/api/tasks/${id}`, {
      method: 'DELETE',
    });
  },

  /**
   * Toggle task completion status
   */
  toggleTaskCompletion: async (id: string): Promise<Task> => {
    return apiRequest<Task>(`/api/tasks/${id}/complete`, {
      method: 'PATCH',
    });
  },
};

/**
 * Authentication API functions
 */
export const authApi = {
  /**
   * Get current user profile
   */
  getCurrentUser: async (): Promise<any> => {
    return apiRequest('/api/auth/me', {
      method: 'GET',
    });
  },
};