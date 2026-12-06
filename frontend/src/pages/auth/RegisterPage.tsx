import React, { useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff, AlertCircle, Loader2, ArrowRight, Check } from 'lucide-react';
import { AuthLayout } from '@/components/auth/AuthLayout';
import { Button } from '@/components/ui/Button';
import { useAuth } from '@/context/AuthContext';
import { ApiRequestError } from '@/services/api';

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [phoneNumber, setPhoneNumber] = useState('');
  const [location, setLocation] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const passwordRules = useMemo(
    () => ({
      minLen: password.length >= 8,
      hasLetter: /[A-Za-z]/.test(password),
      hasNumber: /\d/.test(password),
      matches: password.length > 0 && password === confirmPassword,
    }),
    [password, confirmPassword]
  );

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!fullName.trim() || !email.trim() || !phoneNumber.trim() || !location.trim()) {
      setError('Please complete all required registration fields.');
      return;
    }
    if (!passwordRules.minLen || !passwordRules.hasLetter || !passwordRules.hasNumber) {
      setError('Password must be at least 8 characters and include a letter and a number.');
      return;
    }
    if (!passwordRules.matches) {
      setError('Password and Confirm Password do not match.');
      return;
    }

    setSubmitting(true);
    try {
      await register({
        full_name: fullName.trim(),
        email: email.trim(),
        phone_number: phoneNumber.trim(),
        location: location.trim(),
        password,
        confirm_password: confirmPassword,
      });
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(
        err instanceof ApiRequestError
          ? err.message
          : 'Unable to create your account right now.'
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthLayout
      title="Create farmer account"
      subtitle="Register once to manage multiple farms, soil records, and AI insights."
      footer={
        <>
          Already registered?{' '}
          <Link to="/login" className="text-zinc-100 hover:underline font-medium">
            Sign in
          </Link>
        </>
      }
    >
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        {error && (
          <div
            role="alert"
            className="flex items-start gap-2.5 rounded-xl bg-red-500/10 border border-red-500/25 p-3.5 text-xs text-red-200"
          >
            <AlertCircle className="h-4 w-4 text-red-400 shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}

        <div>
          <label htmlFor="reg-name" className="block text-xs font-medium text-zinc-400 mb-1.5">
            Full Name
          </label>
          <input
            id="reg-name"
            type="text"
            required
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            placeholder="e.g., Aarav Patel"
            className="sais-input"
          />
        </div>

        <div>
          <label htmlFor="reg-email" className="block text-xs font-medium text-zinc-400 mb-1.5">
            Email Address
          </label>
          <input
            id="reg-email"
            type="email"
            autoComplete="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="farmer@example.com"
            className="sais-input"
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
          <div>
            <label htmlFor="reg-phone" className="block text-xs font-medium text-zinc-400 mb-1.5">
              Phone Number
            </label>
            <input
              id="reg-phone"
              type="tel"
              required
              value={phoneNumber}
              onChange={(e) => setPhoneNumber(e.target.value)}
              placeholder="+91 98765 43210"
              className="sais-input"
            />
          </div>
          <div>
            <label htmlFor="reg-location" className="block text-xs font-medium text-zinc-400 mb-1.5">
              Location
            </label>
            <input
              id="reg-location"
              type="text"
              required
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="City, State"
              className="sais-input"
            />
          </div>
        </div>

        <div>
          <label htmlFor="reg-password" className="block text-xs font-medium text-zinc-400 mb-1.5">
            Password
          </label>
          <div className="relative">
            <input
              id="reg-password"
              type={showPassword ? 'text' : 'password'}
              autoComplete="new-password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Minimum 8 characters"
              className="sais-input pr-11"
            />
            <button
              type="button"
              onClick={() => setShowPassword((prev) => !prev)}
              aria-label={showPassword ? 'Hide password' : 'Show password'}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-zinc-500 hover:text-zinc-200 transition-colors"
            >
              {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
        </div>

        <div>
          <label htmlFor="reg-confirm" className="block text-xs font-medium text-zinc-400 mb-1.5">
            Confirm Password
          </label>
          <input
            id="reg-confirm"
            type={showPassword ? 'text' : 'password'}
            autoComplete="new-password"
            required
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            placeholder="Re-enter your password"
            className="sais-input"
          />
        </div>

        {/* Password Checklist */}
        <div className="grid grid-cols-2 gap-1.5 pt-1 text-[11px] text-zinc-500">
          <span className={`inline-flex items-center gap-1.5 ${passwordRules.minLen ? 'text-emerald-400' : ''}`}>
            <Check className="h-3 w-3" /> 8+ characters
          </span>
          <span className={`inline-flex items-center gap-1.5 ${passwordRules.hasLetter ? 'text-emerald-400' : ''}`}>
            <Check className="h-3 w-3" /> Contains letter
          </span>
          <span className={`inline-flex items-center gap-1.5 ${passwordRules.hasNumber ? 'text-emerald-400' : ''}`}>
            <Check className="h-3 w-3" /> Contains number
          </span>
          <span className={`inline-flex items-center gap-1.5 ${passwordRules.matches ? 'text-emerald-400' : ''}`}>
            <Check className="h-3 w-3" /> Passwords match
          </span>
        </div>

        <Button
          type="submit"
          variant="primary"
          size="lg"
          disabled={submitting}
          className="w-full mt-2"
        >
          {submitting ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Creating account...
            </>
          ) : (
            <>
              Create Account
              <ArrowRight className="h-4 w-4" />
            </>
          )}
        </Button>
      </form>
    </AuthLayout>
  );
};
