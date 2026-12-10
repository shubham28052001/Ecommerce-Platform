
import api from "./api";
import axios from "axios";


// Register User
export const registerUser= async (userData)=>{
    const response= await api.post("/auth/register",userData);
    return response.data
};


// Login User
export const loginUser = async (credentials) => {
    const response = await api.post("/auth/login", credentials);
    return response.data;
};

// Get Current User
export const getCurrentUser = async () => {
    const response = await api.get("/auth/me");
    return response.data;
};


// Refresh Access Token
export const refreshToken = async (refreshTokenValue) => {
    const response = await axios.post(
        `${import.meta.env.VITE_API_BASE_URL}/auth/refresh-token`,
        {},
        {
            headers: {
                Authorization: `Bearer ${refreshTokenValue}`
            }
        }
    );

    return response.data;
};

// Logout User
export const logoutUser = async (refreshToken) => {
    const response = await api.post(
        "/auth/logout",
        { refresh_token: refreshToken }
    );

    return response.data;
};