import React from 'react';
import { GoogleLogin } from '@react-oauth/google';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../../store/authStore';
import { toast } from 'react-hot-toast';

const GoogleAuthButton: React.FC<{ mode: 'login' | 'register' }> = ({ mode }) => {
  const navigate = useNavigate();
  const { setLoading } = useAuthStore();

  const handleGoogleSuccess = async (credentialResponse: any) => {
    try {
      setLoading(true);
      
      // Send the Google token to your backend
      const response = await fetch('http://localhost:8000/api/auth/google/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          token: credentialResponse.credential,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        
        // Store tokens
        localStorage.setItem('access_token', data.tokens.access);
        localStorage.setItem('refresh_token', data.tokens.refresh);
        
        // Update auth state by calling getCurrentUser
        const { getCurrentUser } = useAuthStore.getState();
        await getCurrentUser();
        
        toast.success(`${mode === 'login' ? 'Login' : 'Registration'} successful!`);
        navigate('/');
      } else {
        throw new Error('Authentication failed');
      }
    } catch (error: any) {
      console.error('Google auth error:', error);
      toast.error(error.message || `${mode === 'login' ? 'Login' : 'Registration'} failed`);
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleError = () => {
    toast.error('Google authentication failed');
  };

  return (
    <div className="w-full">
      <GoogleLogin
        onSuccess={handleGoogleSuccess}
        onError={handleGoogleError}
        useOneTap
        theme="filled_blue"
        size="large"
        text={mode === 'login' ? 'signin_with' : 'signup_with'}
        shape="rectangular"
      />
    </div>
  );
};

export default GoogleAuthButton;
