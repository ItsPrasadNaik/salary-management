import React, { useState } from "react";
import {
  Table,
  Button,
  Input,
  Select,
  Space,
  Popconfirm,
  Tag,
  App,
  Typography,
  Card,
  Row,
  Col,
} from "antd";
import {
  PlusOutlined,
  SearchOutlined,
  EditOutlined,
  DeleteOutlined,
} from "@ant-design/icons";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import type { ColumnsType } from "antd/es/table";
import type { Employee, EmployeeFormData, EmployeeFilters } from "../types";
import { employeesApi } from "../api/employees";
import EmployeeForm from "../components/EmployeeForm";

const EMPLOYMENT_TYPE_COLORS: Record<string, string> = {
  "Full-time": "green",
  "Part-time": "blue",
  Contract: "orange",
  Intern: "purple",
};

const fmt = new Intl.NumberFormat("en-US", { style: "decimal", maximumFractionDigits: 0 });

const EmployeesPage: React.FC = () => {
  const { message } = App.useApp();
  const queryClient = useQueryClient();

  const [filters, setFilters] = useState<EmployeeFilters>({
    page: 1,
    limit: 20,
  });
  const [modalOpen, setModalOpen] = useState(false);
  const [editingEmployee, setEditingEmployee] = useState<Employee | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ["employees", filters],
    queryFn: () => employeesApi.list(filters),
  });

  const { data: countries = [] } = useQuery({
    queryKey: ["countries"],
    queryFn: employeesApi.countries,
  });

  const { data: departments = [] } = useQuery({
    queryKey: ["departments"],
    queryFn: employeesApi.departments,
  });

  const createMutation = useMutation({
    mutationFn: (payload: EmployeeFormData) => employeesApi.create(payload),
    onSuccess: () => {
      message.success("Employee created");
      queryClient.invalidateQueries({ queryKey: ["employees"] });
      queryClient.invalidateQueries({ queryKey: ["countries"] });
      queryClient.invalidateQueries({ queryKey: ["departments"] });
      setModalOpen(false);
    },
    onError: () => message.error("Failed to create employee"),
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: Partial<EmployeeFormData> }) =>
      employeesApi.update(id, payload),
    onSuccess: () => {
      message.success("Employee updated");
      queryClient.invalidateQueries({ queryKey: ["employees"] });
      setModalOpen(false);
      setEditingEmployee(null);
    },
    onError: () => message.error("Failed to update employee"),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => employeesApi.remove(id),
    onSuccess: () => {
      message.success("Employee removed");
      queryClient.invalidateQueries({ queryKey: ["employees"] });
    },
    onError: () => message.error("Failed to remove employee"),
  });

  const handleSubmit = (values: EmployeeFormData) => {
    if (editingEmployee) {
      updateMutation.mutate({ id: editingEmployee.id, payload: values });
    } else {
      createMutation.mutate(values);
    }
  };

  const openEdit = (employee: Employee) => {
    setEditingEmployee(employee);
    setModalOpen(true);
  };

  const openCreate = () => {
    setEditingEmployee(null);
    setModalOpen(true);
  };

  const columns: ColumnsType<Employee> = [
    {
      title: "Name",
      dataIndex: "full_name",
      key: "full_name",
      sorter: (a, b) => a.full_name.localeCompare(b.full_name),
      width: 180,
    },
    {
      title: "Job Title",
      dataIndex: "job_title",
      key: "job_title",
      width: 200,
      ellipsis: true,
    },
    {
      title: "Department",
      dataIndex: "department",
      key: "department",
      width: 150,
    },
    {
      title: "Country",
      dataIndex: "country",
      key: "country",
      width: 140,
    },
    {
      title: "Salary",
      key: "salary",
      width: 130,
      sorter: (a, b) => a.salary - b.salary,
      render: (_, row) => `${row.currency} ${fmt.format(row.salary)}`,
    },
    {
      title: "Type",
      dataIndex: "employment_type",
      key: "employment_type",
      width: 110,
      render: (type: string) => (
        <Tag color={EMPLOYMENT_TYPE_COLORS[type] ?? "default"}>{type}</Tag>
      ),
    },
    {
      title: "Hire Date",
      dataIndex: "hire_date",
      key: "hire_date",
      width: 110,
    },
    {
      title: "Actions",
      key: "actions",
      width: 100,
      fixed: "right",
      render: (_, row) => (
        <Space>
          <Button
            icon={<EditOutlined />}
            size="small"
            onClick={() => openEdit(row)}
          />
          <Popconfirm
            title="Remove employee?"
            description="This will soft-delete the employee record."
            onConfirm={() => deleteMutation.mutate(row.id)}
          >
            <Button icon={<DeleteOutlined />} size="small" danger />
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <>
      <Card>
        <Row gutter={[16, 16]} align="middle" style={{ marginBottom: 16 }}>
          <Col flex="auto">
            <Space wrap>
              <Input
                prefix={<SearchOutlined />}
                placeholder="Search name, email, title..."
                allowClear
                style={{ width: 280 }}
                onChange={(e) =>
                  setFilters((f) => ({ ...f, search: e.target.value || undefined, page: 1 }))
                }
              />
              <Select
                placeholder="Country"
                allowClear
                style={{ width: 160 }}
                options={countries.map((c) => ({ value: c, label: c }))}
                onChange={(v) => setFilters((f) => ({ ...f, country: v, page: 1 }))}
              />
              <Select
                placeholder="Department"
                allowClear
                style={{ width: 160 }}
                options={departments.map((d) => ({ value: d, label: d }))}
                onChange={(v) => setFilters((f) => ({ ...f, department: v, page: 1 }))}
              />
              <Select
                placeholder="Employment Type"
                allowClear
                style={{ width: 160 }}
                options={["Full-time", "Part-time", "Contract", "Intern"].map((t) => ({
                  value: t,
                  label: t,
                }))}
                onChange={(v) =>
                  setFilters((f) => ({ ...f, employment_type: v, page: 1 }))
                }
              />
            </Space>
          </Col>
          <Col>
            <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>
              Add Employee
            </Button>
          </Col>
        </Row>

        <Typography.Text type="secondary" style={{ display: "block", marginBottom: 8 }}>
          {data ? `${data.total.toLocaleString()} employees` : "Loading..."}
        </Typography.Text>

        <Table<Employee>
          rowKey="id"
          columns={columns}
          dataSource={data?.items}
          loading={isLoading}
          scroll={{ x: 1100 }}
          pagination={{
            current: filters.page,
            pageSize: filters.limit,
            total: data?.total,
            showSizeChanger: true,
            pageSizeOptions: ["10", "20", "50", "100"],
            showTotal: (total, range) =>
              `${range[0]}–${range[1]} of ${total.toLocaleString()}`,
            onChange: (page, pageSize) =>
              setFilters((f) => ({ ...f, page, limit: pageSize })),
          }}
        />
      </Card>

      <EmployeeForm
        open={modalOpen}
        employee={editingEmployee}
        onSubmit={handleSubmit}
        onCancel={() => {
          setModalOpen(false);
          setEditingEmployee(null);
        }}
        loading={createMutation.isPending || updateMutation.isPending}
      />
    </>
  );
};

export default EmployeesPage;
