import { useState } from 'react';
import { Task } from '../../lib/types';
import { taskApi } from '../../lib/api';
import TaskForm from './TaskForm';
import LoadingSpinner from '../ui/LoadingSpinner';

interface TaskCardProps {
  task: Task;
  onToggleComplete: (id: string) => void;
  onUpdate: (task: Task) => void;
  onDelete: (id: string) => void;
}

export default function TaskCard({ task, onToggleComplete, onUpdate, onDelete }: TaskCardProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [isToggling, setIsToggling] = useState(false);

  const handleDelete = async () => {
    if (window.confirm('Are you sure you want to delete this task?')) {
      setIsDeleting(true);
      try {
        await taskApi.deleteTask(task.id);
        onDelete(task.id);
      } catch (error: any) {
        console.error('Error deleting task:', error);
        alert(error.message || 'Failed to delete task');
      } finally {
        setIsDeleting(false);
      }
    }
  };

  const handleUpdate = (updatedTask: Task) => {
    onUpdate(updatedTask);
    setIsEditing(false);
  };

  const handleCancelEdit = () => {
    setIsEditing(false);
  };

  const handleToggleComplete = async () => {
    setIsToggling(true);
    try {
      onToggleComplete(task.id);
    } catch (error) {
      console.error('Error toggling task completion:', error);
    } finally {
      setIsToggling(false);
    }
  };

  return (
    <li className={`bg-white overflow-hidden shadow rounded-lg ${task.isCompleted ? 'border-l-4 border-green-500' : 'border-l-4 border-indigo-500'}`}>
      {isEditing ? (
        <TaskForm
          task={task}
          onTaskCreated={handleUpdate}
          onCancel={handleCancelEdit}
        />
      ) : (
        <div className="px-4 py-5 sm:p-6">
          <div className="flex items-start">
            <div className="flex items-center h-5">
              <input
                id={`task-${task.id}`}
                type="checkbox"
                checked={task.isCompleted}
                onChange={handleToggleComplete}
                disabled={isToggling}
                className="focus:ring-indigo-500 h-4 w-4 text-indigo-600 border-gray-300 rounded disabled:opacity-50"
              />
              {isToggling && (
                <span className="ml-2">
                  <LoadingSpinner size="sm" />
                </span>
              )}
            </div>
            <div className="ml-3 min-w-0 flex-1">
              <p className={`text-sm font-medium ${task.isCompleted ? 'text-gray-500 line-through' : 'text-gray-900'}`}>
                {task.title}
              </p>
              {task.description && (
                <p className={`text-sm ${task.isCompleted ? 'text-gray-400' : 'text-gray-500'} mt-1`}>
                  {task.description}
                </p>
              )}
              <p className="text-xs text-gray-400 mt-2">
                Created: {new Date(task.createdAt).toLocaleDateString()}
              </p>
            </div>
            <div className="ml-4 flex-shrink-0 flex space-x-2">
              <button
                onClick={() => setIsEditing(true)}
                disabled={isDeleting || isToggling}
                className="inline-flex items-center px-2.5 py-0.5 border border-gray-300 shadow-sm text-xs font-medium rounded text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Edit
              </button>
              <button
                onClick={handleDelete}
                disabled={isDeleting || isToggling}
                className="inline-flex items-center px-2.5 py-0.5 border border-transparent text-xs font-medium rounded text-white bg-red-600 hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isDeleting ? (
                  <>
                    <LoadingSpinner size="sm" className="mr-1" />
                    Deleting...
                  </>
                ) : (
                  'Delete'
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </li>
  );
}