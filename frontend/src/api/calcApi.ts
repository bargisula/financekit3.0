import axios from 'axios';

const API_BASE_URL = 'http://localhost:8080';

export interface TvmRequest {
  rate: number;
  nper: number;
  pmt: number;
  pv: number;
  fv: number;
  end_of_period: boolean;
}

export const calcApi = {
  calculateFv: (data: TvmRequest) => 
    axios.post(`${API_BASE_URL}/tools/calculate/fv`, data),
  calculatePv: (data: TvmRequest) => 
    axios.post(`${API_BASE_URL}/tools/calculate/pv`, data),
  calculatePmt: (data: TvmRequest) => 
    axios.post(`${API_BASE_URL}/tools/calculate/pmt`, data),
};
