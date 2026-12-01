import { useState, useEffect, useCallback } from 'react';
import { MegawanRecord, MegawanFilterParams, MegawanFieldOptions } from '../models/megawan.types';
import { PaginationParams } from '../models/common.types';
import { megawanService } from '../services/megawan.service';

export function useMegawanViewModel(onJobStarted?: (jobId: string, title: string, onCompleted?: () => void) => void) {
  const [records, setRecords] = useState<MegawanRecord[]>([]);
  const [total, setTotal] = useState<number>(0);
  const [totalPages, setTotalPages] = useState<number>(1);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Field options (DISTINCT values from DB for dropdowns)
  const [fieldOptions, setFieldOptions] = useState<MegawanFieldOptions>({
    loai_hinh_tb: [],
    loai_kenh: [],
    trang_thai: [],
    ten_thbi: [],
  });

  // Pagination state
  const [pagination, setPagination] = useState<PaginationParams>({
    page: 1,
    page_size: 20,
    sort_by: 'id',
    sort_desc: false,
  });

  // Filter state
  const [filters, setFilters] = useState<MegawanFilterParams>({
    loai_hinh_tb: '',
    ten_th_bao: '',
    dia_chi: '',
    loai_kenh: '',
    svlan_cvlan: '',
    ten_thbi: '',
    all_search: '',
  });

  // Selected record for editing / viewing
  const [selectedRecord, setSelectedRecord] = useState<MegawanRecord | null>(null);
  const [isFormModalOpen, setIsFormModalOpen] = useState<boolean>(false);
  const [isImportModalOpen, setIsImportModalOpen] = useState<boolean>(false);

  const fetchFieldOptions = useCallback(async () => {
    try {
      const data = await megawanService.getFieldOptions();
      setFieldOptions(data);
    } catch {
      // Keep existing options if fetch fails
    }
  }, []);

  useEffect(() => {
    fetchFieldOptions();
  }, [fetchFieldOptions]);

  const fetchRecords = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await megawanService.getRecords(filters, pagination);
      setRecords(data.items);
      setTotal(data.total);
      setTotalPages(data.total_pages);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Không thể tải danh sách dữ liệu.');
    } finally {
      setLoading(false);
    }
  }, [filters, pagination]);

  useEffect(() => {
    fetchRecords();
  }, [fetchRecords]);

  const updateFilter = (key: keyof MegawanFilterParams, value: string) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
    setPagination((prev) => ({ ...prev, page: 1 }));
  };

  const clearFilters = () => {
    setFilters({
      loai_hinh_tb: '',
      ten_th_bao: '',
      dia_chi: '',
      loai_kenh: '',
      svlan_cvlan: '',
      ten_thbi: '',
      all_search: '',
    });
    setPagination((prev) => ({ ...prev, page: 1 }));
  };

  const changePage = (page: number) => {
    setPagination((prev) => ({ ...prev, page }));
  };

  const changePageSize = (pageSize: number) => {
    setPagination((prev) => ({ ...prev, page_size: pageSize, page: 1 }));
  };

  const saveRecord = async (data: Partial<MegawanRecord>): Promise<boolean> => {
    setLoading(true);
    try {
      if (selectedRecord?.id) {
        await megawanService.update(selectedRecord.id, {
          ...data,
          expect_update_at: selectedRecord.update_at,
        });
      } else {
        await megawanService.create(data);
      }
      setIsFormModalOpen(false);
      setSelectedRecord(null);
      await fetchRecords();
      fetchFieldOptions();
      return true;
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Có lỗi xảy ra khi lưu bản ghi.');
      return false;
    } finally {
      setLoading(false);
    }
  };

  const deleteRecord = async (id: number): Promise<boolean> => {
    if (!window.confirm('Bạn có chắc chắn muốn xóa bản ghi này không?')) return false;
    setLoading(true);
    try {
      await megawanService.delete(id);
      await fetchRecords();
      return true;
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Có lỗi xảy ra khi xóa bản ghi.');
      return false;
    } finally {
      setLoading(false);
    }
  };

  const handleImportExcel = async (
    file: File,
    fileType: 'megawan_metronet' | 'thbi_access' = 'megawan_metronet'
  ) => {
    try {
      const res = await megawanService.importExcel(file, fileType);
      setIsImportModalOpen(false);
      if (onJobStarted) {
        // Pass fetchRecords & fetchFieldOptions as completion callback so table and options auto-refresh when import finishes
        const title =
          fileType === 'thbi_access'
            ? 'Nhập dữ liệu Thiết bị OLT'
            : 'Nhập dữ liệu Excel Megawan / Metronet';
        onJobStarted(res.job_id, title, () => {
          fetchRecords();
          fetchFieldOptions();
          setIsImportModalOpen(true);
        });
      }
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Lỗi nhập dữ liệu.');
    }
  };

  const handleExportExcel = async () => {
    try {
      const res = await megawanService.exportExcel(filters);
      if (onJobStarted) {
        onJobStarted(res.job_id, 'Xuất báo cáo Excel Megawan / Metronet');
      }
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Không thể khởi tạo tiến trình xuất báo cáo.');
    }
  };

  return {
    records,
    total,
    totalPages,
    loading,
    error,
    filters,
    pagination,
    selectedRecord,
    isFormModalOpen,
    isImportModalOpen,
    setSelectedRecord,
    setIsFormModalOpen,
    setIsImportModalOpen,
    updateFilter,
    clearFilters,
    changePage,
    changePageSize,
    fetchRecords,
    fetchFieldOptions,
    fieldOptions,
    saveRecord,
    deleteRecord,
    handleImportExcel,
    handleExportExcel,
  };
}

