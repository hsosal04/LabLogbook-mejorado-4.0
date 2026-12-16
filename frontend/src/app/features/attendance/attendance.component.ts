import { CommonModule } from '@angular/common';
import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';

import { AuthService } from '../../core/services/auth.service';
import { AttendanceService } from '../../core/services/attendance.service';
import { LabsService } from '../../core/services/labs.service';
import { UsersService } from '../../core/services/users.service';

@Component({
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <section class="page-header card page-header-accent">
      <div>
        <span class="badge badge-primary">Asistencias</span>
        <h1>Control de asistencias</h1>
        <p class="muted">
          Registro y consulta de entradas y salidas de estudiantes.
        </p>
      </div>

      <div class="hero-stats compact-stats">
        <div class="stat-pill">
          <span class="stat-label">Registros</span>
          <strong>{{ records().length }}</strong>
        </div>

        <div class="stat-pill">
          <span class="stat-label">Abiertas</span>
          <strong>{{ openCount() }}</strong>
        </div>
      </div>
    </section>

    <section class="grid grid-2 page-section">

      @if (canCaptureForOthers()) {
        <div class="card card-accent">
          <h2>Registrar entrada de asistencia</h2>

          <p class="muted">
            Seleccione al estudiante y el laboratorio correspondiente.
            La hora de entrada se registra automáticamente.
          </p>

          @if (formError()) {
            <div class="alert alert-error" role="alert">
              {{ formError() }}
            </div>
          }

          <form [formGroup]="form" (ngSubmit)="createEntry()">

            <div>
              <label for="attendance-user">Estudiante</label>

              <select
                id="attendance-user"
                formControlName="user"
              >
                <option value="">Seleccione un estudiante</option>

                @for (user of users(); track user.id) {
                  <option [value]="user.id">
                    {{ user.first_name }} {{ user.last_name }}
                    · {{ user.enrollment || user.matricula || user.email }}
                  </option>
                }
              </select>
            </div>

            <div>
              <label for="attendance-lab">Laboratorio</label>

              <select
                id="attendance-lab"
                formControlName="lab"
              >
                <option value="">Seleccione un laboratorio</option>

                @for (lab of labs(); track lab.id) {
                  <option [value]="lab.id">
                    {{ lab.code }} · {{ lab.name }}
                  </option>
                }
              </select>
            </div>

            @if (labs().length === 0) {
              <p class="muted">
                No hay laboratorios disponibles para registrar asistencias.
              </p>
            }

            <button
              class="btn-primary"
              type="submit"
              [disabled]="form.invalid || saving() || labs().length === 0"
            >
              {{ saving() ? 'Registrando...' : 'Registrar entrada' }}
            </button>

          </form>
        </div>
      } @else {
        <div class="card card-accent">
          <h2>Consulta de asistencias</h2>

          <p class="muted">
            Tu perfil tiene permisos de consulta.
            El registro de entradas y salidas corresponde al Administrador
            y al Supervisor de laboratorio.
          </p>
        </div>
      }

      <div class="card table-wrap card-glow">

        <div class="section-title-row">
          <div>
            <h2>Línea de tiempo de asistencias</h2>

            <p class="muted">
              Consulta de entradas, salidas y duración de las sesiones.
            </p>
          </div>

          <button
            class="btn-secondary"
            type="button"
            (click)="reload()"
            [disabled]="loading()"
          >
            {{ loading() ? 'Actualizando...' : 'Actualizar' }}
          </button>
        </div>

        @if (tableError()) {
          <div class="alert alert-error" role="alert">
            {{ tableError() }}
          </div>
        }

        @if (loading()) {
          <div class="empty-state">
            Cargando registros de asistencia...
          </div>
        } @else {
          <table>
            <thead>
              <tr>
                <th>Usuario</th>
                <th>Laboratorio</th>
                <th>Entrada</th>
                <th>Salida</th>
                <th>Estado</th>
                @if (canCaptureForOthers()) {
                  <th>Acción</th>
                }
              </tr>
            </thead>

            <tbody>
              @for (item of records(); track item.id) {
                <tr>
                  <td>
                    <strong>
                      {{ item.user_name || 'Usuario #' + item.user }}
                    </strong>
                  </td>

                  <td>
                    {{ item.lab_name || 'Laboratorio #' + item.lab }}
                  </td>

                  <td>
                    {{
                      item.entry_time
                        ? (item.entry_time | date:'medium')
                        : '-'
                    }}
                  </td>

                  <td>
                    {{
                      item.exit_time
                        ? (item.exit_time | date:'medium')
                        : 'Abierta'
                    }}
                  </td>

                  <td>
                    <span
                      class="status-chip"
                      [class.status-open]="!item.exit_time"
                      [class.status-closed]="!!item.exit_time"
                    >
                      {{ item.exit_time ? 'Cerrada' : 'Abierta' }}
                    </span>
                  </td>

                  @if (canCaptureForOthers()) {
                    <td>
                      @if (!item.exit_time) {
                        <button
                          class="btn-secondary"
                          type="button"
                          (click)="closeAttendance(item.id)"
                          [disabled]="closingId() === item.id"
                        >
                          {{
                            closingId() === item.id
                              ? 'Registrando...'
                              : 'Registrar salida'
                          }}
                        </button>
                      } @else {
                        <span class="muted">Completado</span>
                      }
                    </td>
                  }
                </tr>
              } @empty {
                <tr>
                  <td [attr.colspan]="canCaptureForOthers() ? 6 : 5">
                    <div class="empty-state">
                      Aún no hay registros de asistencia disponibles.
                    </div>
                  </td>
                </tr>
              }
            </tbody>
          </table>
        }

      </div>
    </section>
  `,
})
export class AttendanceComponent implements OnInit {

  private fb = inject(FormBuilder);

  private auth = inject(AuthService);
  private attendanceService = inject(AttendanceService);
  private labsService = inject(LabsService);
  private usersService = inject(UsersService);

  private role = this.auth.currentUser()?.role || 'STUDENT';

  // Permisos de captura de asistencias.
  canCaptureForOthers = signal(
    this.role === 'ADMIN' || this.role === 'SUPERVISOR'
  );

  // Datos de la pantalla.
  records = signal<any[]>([]);
  labs = signal<any[]>([]);
  users = signal<any[]>([]);

  // Estados de carga.
  loading = signal(false);
  saving = signal(false);
  closingId = signal<number | null>(null);

  // Mensajes.
  formError = signal('');
  tableError = signal('');

  // Total de asistencias abiertas.
  openCount = computed(() =>
    this.records().filter(item =>
      !item.exit_time &&
      item.status !== 'CANCELLED'
    ).length
  );

  // Formulario de registro.
  // La hora de entrada la genera el backend.
  form = this.fb.group({
    user: ['', Validators.required],
    lab: ['', Validators.required],
  });

  ngOnInit(): void {

    this.reload();

    if (this.canCaptureForOthers()) {

      this.loadLabs();
      this.loadUsers();

    }
  }

  /**
   * Carga los laboratorios disponibles.
   */
  loadLabs(): void {

    this.labsService.listLabs().subscribe({

      next: (res) => {

        this.labs.set(res.results || []);

      },

      error: (error) => {

        console.error('Error al cargar laboratorios:', error);

        this.formError.set(
          'No se pudieron cargar los laboratorios.'
        );

      },

    });

  }

  /**
   * Carga estudiantes activos.
   */
  loadUsers(): void {

    this.usersService.list().subscribe({

      next: (res) => {

        const allowedRoles = ['STUDENT'];

        this.users.set(
          (res.results || []).filter((user: any) =>
            allowedRoles.includes(user.role) &&
            user.is_active === true
          )
        );

      },

      error: (error) => {

        console.error('Error al cargar usuarios:', error);

        this.formError.set(
          'No se pudieron cargar los estudiantes.'
        );

      },

    });

  }

  /**
   * Consulta los registros de asistencia.
   */
  reload(): void {

    this.loading.set(true);
    this.tableError.set('');

    this.attendanceService.list().subscribe({

      next: (res) => {

        this.records.set(res.results || []);
        this.loading.set(false);

      },

      error: (error) => {

        console.error('Error al cargar asistencias:', error);

        this.tableError.set(
          'No se pudieron cargar los registros de asistencia.'
        );

        this.loading.set(false);

      },

    });

  }

  /**
   * Registra la entrada de un estudiante.
   * Django establece automáticamente la fecha y hora.
   */
  createEntry(): void {

    if (
      this.form.invalid ||
      !this.canCaptureForOthers() ||
      this.saving()
    ) {
      this.form.markAllAsTouched();
      return;
    }

    this.formError.set('');

    const raw = this.form.getRawValue();

    const payload = {
      user: Number(raw.user),
      lab: Number(raw.lab),
    };

    this.saving.set(true);

    this.attendanceService.create(payload).subscribe({

      next: () => {

        this.saving.set(false);

        this.form.reset({
          user: '',
          lab: '',
        });

        this.reload();

      },

      error: (error) => {

        console.error('Error al registrar asistencia:', error);

        const backendError = error?.error;

        const message =
          backendError?.user?.[0] ||
          backendError?.lab?.[0] ||
          backendError?.detail ||
          backendError?.non_field_errors?.[0] ||
          'No se pudo registrar la entrada.';

        this.formError.set(message);

        this.saving.set(false);

      },

    });

  }

  /**
   * Registra la salida de un estudiante.
   * La hora se determina desde Django.
   */
  closeAttendance(id: number): void {

    if (
      !this.canCaptureForOthers() ||
      this.closingId() !== null
    ) {
      return;
    }

    const confirmed = confirm(
      '¿Deseas registrar la salida de este estudiante?'
    );

    if (!confirmed) {
      return;
    }

    this.closingId.set(id);
    this.tableError.set('');

    this.attendanceService.close(id).subscribe({

      next: () => {

        this.closingId.set(null);

        this.reload();

      },

      error: (error) => {

        console.error('Error al cerrar asistencia:', error);

        const backendError = error?.error;

        this.tableError.set(
          backendError?.detail ||
          'No se pudo registrar la salida.'
        );

        this.closingId.set(null);

      },

    });

  }

}
