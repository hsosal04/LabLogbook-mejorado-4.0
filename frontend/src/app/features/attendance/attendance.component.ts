import { CommonModule } from '@angular/common';
import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';

import { AuthService } from '../../core/services/auth.service';
import { AttendanceService } from '../../core/services/attendance.service';
import { LabsService } from '../../core/services/labs.service';

@Component({
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <section class="page-header card page-header-accent">
      <div>
        <span class="badge badge-primary">Asistencias</span>
        <h1>Control de asistencias</h1>
        <p class="muted">
          Registro y consulta de entradas y salidas de laboratorio.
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

      @if (canRegisterOwn()) {
        <div class="card card-accent">
          <h2>Registrar mi entrada</h2>

          <p class="muted">
            Selecciona el laboratorio. Tu entrada se registrará
            automáticamente con tu usuario y la hora del servidor.
          </p>

          @if (formError()) {
            <div class="alert alert-error" role="alert">
              {{ formError() }}
            </div>
          }

          <form [formGroup]="form" (ngSubmit)="createEntry()">
            <div>
              <label for="attendance-lab">Laboratorio</label>

              <select id="attendance-lab" formControlName="lab">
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
                No hay laboratorios disponibles.
              </p>
            }

            <button
              class="btn-primary"
              type="submit"
              [disabled]="form.invalid || saving() || labs().length === 0 || hasOpenAttendance()"
            >
              {{ saving() ? 'Registrando...' : 'Registrar mi entrada' }}
            </button>

            @if (hasOpenAttendance()) {
              <p class="muted">
                Ya tienes una asistencia abierta. Registra tu salida
                antes de iniciar otra.
              </p>
            }
          </form>
        </div>
      } @else {
        <div class="card card-accent">
          <h2>Consulta de asistencias</h2>
          <p class="muted">
            Puedes consultar los registros correspondientes a tus permisos.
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
                @if (canRegisterOwn()) {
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
                    {{ item.entry_time ? (item.entry_time | date:'medium') : '-' }}
                  </td>

                  <td>
                    {{ item.exit_time ? (item.exit_time | date:'medium') : 'Abierta' }}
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

                  @if (canRegisterOwn()) {
                    <td>
                      @if (!item.exit_time && item.status !== 'CANCELLED') {
                        <button
                          class="btn-secondary"
                          type="button"
                          (click)="closeAttendance(item.id)"
                          [disabled]="closingId() === item.id"
                        >
                          {{ closingId() === item.id ? 'Registrando...' : 'Registrar salida' }}
                        </button>
                      } @else {
                        <span class="muted">Completado</span>
                      }
                    </td>
                  }
                </tr>
              } @empty {
                <tr>
                  <td [attr.colspan]="canRegisterOwn() ? 6 : 5">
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

  private role = this.auth.currentUser()?.role || 'STUDENT';

  canRegisterOwn = signal(
    this.role === 'PROFESSOR' || this.role === 'STUDENT'
  );

  records = signal<any[]>([]);
  labs = signal<any[]>([]);

  loading = signal(false);
  saving = signal(false);
  closingId = signal<number | null>(null);

  formError = signal('');
  tableError = signal('');

  openCount = computed(() =>
    this.records().filter(item =>
      !item.exit_time && item.status !== 'CANCELLED'
    ).length
  );

  hasOpenAttendance = computed(() =>
    this.records().some(item =>
      !item.exit_time && item.status !== 'CANCELLED'
    )
  );

  form = this.fb.group({
    lab: ['', Validators.required],
  });

  ngOnInit(): void {
    this.reload();

    if (this.canRegisterOwn()) {
      this.loadLabs();
    }
  }

  loadLabs(): void {
    this.labsService.listLabs().subscribe({
      next: (res) => {
        this.labs.set(res.results || []);
      },
      error: (error) => {
        console.error('Error al cargar laboratorios:', error);
        this.formError.set('No se pudieron cargar los laboratorios.');
      },
    });
  }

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

  createEntry(): void {
    if (
      this.form.invalid ||
      !this.canRegisterOwn() ||
      this.saving() ||
      this.hasOpenAttendance()
    ) {
      this.form.markAllAsTouched();
      return;
    }

    this.formError.set('');

    const raw = this.form.getRawValue();

    const payload = {
      lab: Number(raw.lab),
    };

    this.saving.set(true);

    this.attendanceService.create(payload).subscribe({
      next: () => {
        this.saving.set(false);
        this.form.reset({ lab: '' });
        this.reload();
      },
      error: (error) => {
        console.error('Error al registrar asistencia:', error);

        const backendError = error?.error;

        this.formError.set(
          backendError?.user?.[0] ||
          backendError?.lab?.[0] ||
          backendError?.detail ||
          backendError?.non_field_errors?.[0] ||
          'No se pudo registrar la entrada.'
        );

        this.saving.set(false);
      },
    });
  }

  closeAttendance(id: number): void {
    if (
      !this.canRegisterOwn() ||
      this.closingId() !== null
    ) {
      return;
    }

    const confirmed = confirm(
      '¿Deseas registrar tu salida de este laboratorio?'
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

        this.tableError.set(
          error?.error?.detail ||
          'No se pudo registrar la salida.'
        );

        this.closingId.set(null);
      },
    });
  }
}
