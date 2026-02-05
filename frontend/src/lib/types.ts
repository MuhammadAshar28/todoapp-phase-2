// Task interface for type safety
export interface Task {
  id: string;
  userId: string;
  title: string;
  description?: string;
  isCompleted: boolean;
  createdAt: string;
  updatedAt: string;
}

// Task creation interface
export interface CreateTaskData {
  title: string;
  description?: string;
  isCompleted?: boolean;
}

// Task update interface
export interface UpdateTaskData {
  title?: string;
  description?: string;
  isCompleted?: boolean;
}

// API response interfaces
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  pagination: {
    page: number;
    limit: number;
    total: number;
    hasNext: boolean;
    hasPrev: boolean;
  };
}