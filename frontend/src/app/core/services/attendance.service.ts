import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';

import { API_BASE_URL } from './api-base';
import { Attendance } from '../models/models';

@Injectable({
  providedIn: 'root'
})
export class AttendanceService {

  private readonly apiUrl = `${API_BASE_URL}/attendance/`;

  constructor(private http: HttpClient) {}

  /**
   * Obtener registros de asistencia.
   */
  list(pageSize = 100) {

    const params = new HttpParams()
      .set('page_size', String(pageSize));

    return this.http.get<{
      count: number;
      results: Attendance[];
    }>(this.apiUrl, { params });

  }

  /**
   * Registrar entrada de un estudiante.
   * Django establece automáticamente entry_time.
   */
  create(payload: {
    user: number;
    lab: number;
  }) {

    return this.http.post<Attendance>(
      this.apiUrl,
      payload
    );

  }

  /**
   * Registrar salida de un estudiante.
   * Django establece automáticamente exit_time.
   */
  close(id: number) {

    return this.http.post<Attendance>(
      `${this.apiUrl}${id}/close/`,
      {}
    );

  }

}
