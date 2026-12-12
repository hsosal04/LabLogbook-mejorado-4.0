
import { Component, inject, signal } from '@angular/core';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import {
  FormBuilder,
  ReactiveFormsModule,
  Validators
} from '@angular/forms';

import { AuthService } from '../../core/services/auth.service';

@Component({
  standalone: true,
  selector: 'app-login',
  imports: [ReactiveFormsModule, RouterLink],
  template: `
    <section class="hero hero-gradient auth-page">
      <div class="auth-shell card glass-card"
           style="max-width:560px; width:100%;">

        <div class="auth-brand-visual">
          <img src="/assets/images/buap-logo.png" alt="BUAP" />
          <span>Benemérita Universidad Autónoma de Puebla</span>
        </div>

        <span class="badge badge-primary">Acceso</span>

        <h2>Iniciar sesión</h2>

        <p class="muted">
          Ingresa con tu usuario, matrícula o correo electrónico
          para acceder a los módulos autorizados.
        </p>

        <form [formGroup]="loginForm" (ngSubmit)="submit()">

          <div>
            <label>Usuario, correo o matrícula</label>

            <input
              type="text"
              formControlName="identifier"
              autocomplete="username"
              placeholder="Ej. 202058364"
            />
          </div>

          <div>
            <label>Contraseña</label>

            <input
              type="password"
              formControlName="password"
              autocomplete="current-password"
              placeholder="Ingresa tu contraseña"
            />
          </div>

          @if (errorMessage()) {
            <div class="card"
                 style="padding:0.85rem; margin:1rem 0;
                        border:1px solid #dc6262;">

              <p style="color:#dc6262; margin:0;">
                {{ errorMessage() }}
              </p>
            </div>
          }

          <button
            class="btn-primary"
            type="submit"
            [disabled]="loginForm.invalid || loading()">

            {{ loading() ? 'Verificando...' : 'Iniciar sesión' }}

          </button>

        </form>

        <button
          class="btn-secondary"
          style="margin-top:1rem; width:100%;"
          type="button"
          (click)="showForgot.set(!showForgot())">

          Olvidé mi contraseña

        </button>

        @if (showForgot()) {
          <div class="card"
               style="margin-top:1rem; padding:1rem;">

            <h3>Recuperar contraseña</h3>

            <form
              [formGroup]="forgotForm"
              (ngSubmit)="sendRecovery()">

              <div>
                <label>Correo o matrícula</label>
                <input formControlName="identifier" />
              </div>

              <button
                class="btn-primary"
                type="submit"
                [disabled]="forgotForm.invalid">

                Enviar recuperación

              </button>

            </form>

            @if (resetPreview()) {
              <p class="muted" style="margin-top:0.75rem;">
                Vista previa de recuperación:
                uid={{ resetPreview()?.uid }}
                token={{ resetPreview()?.token }}
              </p>
            }

          </div>
        }

        @if (showReset()) {
          <div class="card"
               style="margin-top:1rem; padding:1rem;">

            <h3>Restablecer contraseña</h3>

            <form
              [formGroup]="resetForm"
              (ngSubmit)="resetPassword()">

              <div>
                <label>Nueva contraseña</label>
                <input
                  type="password"
                  formControlName="new_password"
                />
              </div>

              <div>
                <label>Confirmar nueva contraseña</label>
                <input
                  type="password"
                  formControlName="confirm_password"
                />
              </div>

              <button
                class="btn-primary"
                type="submit"
                [disabled]="resetForm.invalid">

                Restablecer contraseña

              </button>

            </form>
          </div>
        }

        <p class="muted" style="margin-top:1rem;">
          ¿Aún no tienes cuenta?
          <a routerLink="/register" class="inline-link">
            Crear una
          </a>
        </p>

      </div>
    </section>
  `
})
export class LoginComponent {

  private fb = inject(FormBuilder);
  private auth = inject(AuthService);
  private router = inject(Router);
  private route = inject(ActivatedRoute);

  loading = signal(false);
  errorMessage = signal('');

  showForgot = signal(false);
  showReset = signal(false);

  resetPreview = signal<{
    uid: string;
    token: string;
  } | null>(null);

  loginForm = this.fb.group({
    identifier: ['', Validators.required],
    password: ['', Validators.required]
  });

  forgotForm = this.fb.group({
    identifier: ['', Validators.required]
  });

  resetForm = this.fb.group({
    new_password: [
      '',
      [Validators.required, Validators.minLength(8)]
    ],
    confirm_password: ['', Validators.required]
  });

  constructor() {
    this.route.queryParamMap.subscribe(params => {
      const uid = params.get('uid');
      const token = params.get('token');

      this.showReset.set(!!uid && !!token);
    });
  }

  submit(): void {

    if (this.loginForm.invalid || this.loading()) {
      this.loginForm.markAllAsTouched();
      return;
    }

    const identifier = (
      this.loginForm.controls.identifier.value || ''
    ).trim();

    const password =
      this.loginForm.controls.password.value || '';

    this.errorMessage.set('');
    this.loading.set(true);

    this.auth.login({
      username: identifier,
      password
    }).subscribe({

      next: (response) => {
        this.loading.set(false);

        // El servicio debe guardar los tokens antes de emitir.
        this.router.navigate(['/app/dashboard']);
      },

      error: (error) => {
        this.loading.set(false);

        const status = error?.status;

        if (status === 0) {
          this.errorMessage.set(
            'No se puede conectar con Django. Comprueba que el backend esté iniciado en el puerto 8000.'
          );
        } else if (status === 400 || status === 401) {
          this.errorMessage.set(
            error?.error?.detail ||
            'Usuario o contraseña incorrectos.'
          );
        } else if (status === 404) {
          this.errorMessage.set(
            'No se encontró la ruta de autenticación. Revisa la URL de la API.'
          );
        } else if (status >= 500) {
          this.errorMessage.set(
            'El servidor presentó un error interno. Revisa la terminal de Django.'
          );
        } else {
          this.errorMessage.set(
            error?.error?.detail ||
            'No fue posible iniciar sesión.'
          );
        }
      }

    });
  }

  sendRecovery(): void {

    if (this.forgotForm.invalid) return;

    const identifier =
      this.forgotForm.controls.identifier.value || '';

    this.auth.forgotPassword(identifier).subscribe({

      next: (response) => {
        this.resetPreview.set(response.debug_reset || null);
        alert(response.detail);
      },

      error: (error) => {
        alert(
          error?.error?.detail ||
          'No se pudo iniciar la recuperación.'
        );
      }

    });
  }

  resetPassword(): void {

    if (this.resetForm.invalid) return;

    const uid =
      this.route.snapshot.queryParamMap.get('uid') || '';

    const token =
      this.route.snapshot.queryParamMap.get('token') || '';

    const raw = this.resetForm.getRawValue();

    if (raw.new_password !== raw.confirm_password) {
      this.errorMessage.set(
        'Las contraseñas nuevas no coinciden.'
      );
      return;
    }

    this.auth.resetPassword({
      uid,
      token,
      new_password: raw.new_password || '',
      confirm_password: raw.confirm_password || ''
    }).subscribe({

      next: () => {
        alert('La contraseña fue restablecida correctamente.');
        this.router.navigate(['/login']);
      },

      error: (error) => {
        alert(
          error?.error?.detail ||
          'No se pudo restablecer la contraseña.'
        );
      }

    });
  }
}
