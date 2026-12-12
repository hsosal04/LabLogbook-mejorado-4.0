
import { Injectable, computed, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { tap } from 'rxjs/operators';
import { API_BASE_URL } from './api-base';
import { User } from '../models/models';

interface AuthResponse {
  access: string;
  refresh: string;
  user: User;
}

interface LoginPayload {
  username: string;
  password: string;
}

@Injectable({
  providedIn: 'root'
})
export class AuthService {

  private currentUserSignal = signal<User | null>(
    this.readStoredUser()
  );

  private accessTokenSignal = signal<string | null>(
    localStorage.getItem('access_token')
  );

  currentUser = computed(() => this.currentUserSignal());

  isAuthenticated = computed(
    () => !!this.accessTokenSignal()
  );

  constructor(
    private http: HttpClient,
    private router: Router
  ) {}

  // =====================================================
  // INICIAR SESIÓN
  // =====================================================

  login(payload: LoginPayload) {

    const identifier = payload.username.trim();

    const loginData = {
      identifier: identifier,
      username: identifier,
      password: payload.password
    };

    const baseUrl = API_BASE_URL.replace(/\/+$/, '');

    return this.http.post<AuthResponse>(
      `${baseUrl}/auth/login/`,
      loginData
    ).pipe(

      tap((response) => {

        if (!response.access || !response.refresh || !response.user) {
          throw new Error(
            'La respuesta del servidor está incompleta.'
          );
        }

        // Guardar tokens
        localStorage.setItem(
          'access_token',
          response.access
        );

        localStorage.setItem(
          'refresh_token',
          response.refresh
        );

        // Guardar usuario
        localStorage.setItem(
          'user',
          JSON.stringify(response.user)
        );

        // Actualizar estado de Angular
        this.accessTokenSignal.set(response.access);

        this.currentUserSignal.set(response.user);

      })
    );
  }

  // =====================================================
  // REGISTRO
  // =====================================================

  register(payload: Record<string, unknown>) {

    const baseUrl = API_BASE_URL.replace(/\/+$/, '');

    return this.http.post(
      `${baseUrl}/auth/register/`,
      payload
    );
  }

  // =====================================================
  // OBTENER USUARIO ACTUAL
  // =====================================================

  fetchMe() {

    const baseUrl = API_BASE_URL.replace(/\/+$/, '');

    return this.http.get<User>(
      `${baseUrl}/auth/me/`
    ).pipe(

      tap(user => {

        localStorage.setItem(
          'user',
          JSON.stringify(user)
        );

        this.currentUserSignal.set(user);

      })
    );
  }

  // =====================================================
  // CAMBIAR CONTRASEÑA
  // =====================================================

  changePassword(payload: {
    current_password: string;
    new_password: string;
    confirm_password: string;
  }) {

    const baseUrl = API_BASE_URL.replace(/\/+$/, '');

    return this.http.post(
      `${baseUrl}/auth/change-password/`,
      payload
    );
  }

  // =====================================================
  // COMPROBAR SEGURIDAD DE CONTRASEÑA
  // =====================================================

  checkPasswordStrength(password: string) {

    const baseUrl = API_BASE_URL.replace(/\/+$/, '');

    return this.http.post<{
      strength: 'DEBIL' | 'MEDIA' | 'ALTA'
    }>(
      `${baseUrl}/auth/password-strength/`,
      { password }
    );
  }

  // =====================================================
  // RECUPERAR CONTRASEÑA
  // =====================================================

  forgotPassword(identifier: string) {

    const baseUrl = API_BASE_URL.replace(/\/+$/, '');

    return this.http.post<{
      detail: string;
      debug_reset?: {
        uid: string;
        token: string;
      };
    }>(
      `${baseUrl}/auth/forgot-password/`,
      { identifier }
    );
  }

  // =====================================================
  // RESTABLECER CONTRASEÑA
  // =====================================================

  resetPassword(payload: {
    uid: string;
    token: string;
    new_password: string;
    confirm_password: string;
  }) {

    const baseUrl = API_BASE_URL.replace(/\/+$/, '');

    return this.http.post(
      `${baseUrl}/auth/reset-password/`,
      payload
    );
  }

  // =====================================================
  // CERRAR SESIÓN
  // =====================================================

  logout() {

    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');

    this.accessTokenSignal.set(null);
    this.currentUserSignal.set(null);

    this.router.navigate(['/login']);
  }

  // =====================================================
  // RECUPERAR USUARIO AL RECARGAR LA PÁGINA
  // =====================================================

  private readStoredUser(): User | null {

    const raw = localStorage.getItem('user');

    if (!raw) {
      return null;
    }

    try {
      return JSON.parse(raw) as User;
    } catch {
      localStorage.removeItem('user');
      return null;
    }
  }
}
