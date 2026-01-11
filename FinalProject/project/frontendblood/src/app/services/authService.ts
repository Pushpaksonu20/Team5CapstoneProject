import { apiFetch } from './api';

export const authService = {
    login: async (username: string, password: string) => {
        const data = await apiFetch('/auth/login/', {
            method: 'POST',
            body: JSON.stringify({ username, password }),
        });
        return data; // Returns { access, refresh, role, username, user_id }
    },

    register: async (userData: any) => {
        const data = await apiFetch('/auth/register/', {
            method: 'POST',
            body: JSON.stringify(userData),
        });
        return data;
    },

    getProfile: async () => {
        return apiFetch('/auth/profile/');
    },
};
