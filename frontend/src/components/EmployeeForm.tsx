import React, { useEffect } from "react";
import {
  Modal,
  Form,
  Input,
  InputNumber,
  Select,
  DatePicker,
  Row,
  Col,
} from "antd";
import dayjs from "dayjs";
import type { Employee, EmployeeFormData } from "../types";

const DEPARTMENTS = [
  "Engineering", "Data Science", "Product", "Finance", "HR",
  "Marketing", "Operations", "Sales", "Customer Success",
  "Design", "Quality Assurance", "Legal",
];

const COUNTRIES = [
  "United States", "United Kingdom", "Germany", "France", "Canada",
  "Australia", "India", "Singapore", "Japan", "Brazil",
];

const CURRENCIES = ["USD", "GBP", "EUR", "CAD", "AUD", "INR", "SGD", "JPY", "BRL"];
const EMPLOYMENT_TYPES = ["Full-time", "Part-time", "Contract", "Intern"];

interface Props {
  open: boolean;
  employee?: Employee | null;
  onSubmit: (values: EmployeeFormData) => void;
  onCancel: () => void;
  loading?: boolean;
}

const EmployeeForm: React.FC<Props> = ({
  open,
  employee,
  onSubmit,
  onCancel,
  loading,
}) => {
  const [form] = Form.useForm<EmployeeFormData & { hire_date_picker: dayjs.Dayjs }>();
  const isEdit = Boolean(employee);

  useEffect(() => {
    if (open && employee) {
      form.setFieldsValue({
        ...employee,
        hire_date_picker: dayjs(employee.hire_date),
      });
    } else if (open) {
      form.resetFields();
      form.setFieldsValue({ currency: "USD", employment_type: "Full-time" });
    }
  }, [open, employee, form]);

  const handleOk = async () => {
    const values = await form.validateFields();
    const { hire_date_picker, ...rest } = values as typeof values & { hire_date_picker: dayjs.Dayjs };
    onSubmit({
      ...rest,
      hire_date: hire_date_picker.format("YYYY-MM-DD"),
    });
  };

  return (
    <Modal
      title={isEdit ? "Edit Employee" : "Add Employee"}
      open={open}
      onOk={handleOk}
      onCancel={onCancel}
      confirmLoading={loading}
      width={720}
      destroyOnClose
    >
      <Form form={form} layout="vertical" style={{ marginTop: 16 }}>
        <Row gutter={16}>
          <Col span={12}>
            <Form.Item
              name="first_name"
              label="First Name"
              rules={[{ required: true, message: "Required" }]}
            >
              <Input placeholder="Alice" />
            </Form.Item>
          </Col>
          <Col span={12}>
            <Form.Item
              name="last_name"
              label="Last Name"
              rules={[{ required: true, message: "Required" }]}
            >
              <Input placeholder="Johnson" />
            </Form.Item>
          </Col>
        </Row>

        <Form.Item
          name="email"
          label="Email"
          rules={[
            { required: true, message: "Required" },
            { type: "email", message: "Enter a valid email" },
          ]}
        >
          <Input placeholder="alice.johnson@company.com" />
        </Form.Item>

        <Row gutter={16}>
          <Col span={12}>
            <Form.Item
              name="job_title"
              label="Job Title"
              rules={[{ required: true, message: "Required" }]}
            >
              <Input placeholder="Software Engineer" />
            </Form.Item>
          </Col>
          <Col span={12}>
            <Form.Item
              name="department"
              label="Department"
              rules={[{ required: true, message: "Required" }]}
            >
              <Select options={DEPARTMENTS.map((d) => ({ value: d, label: d }))} />
            </Form.Item>
          </Col>
        </Row>

        <Row gutter={16}>
          <Col span={12}>
            <Form.Item
              name="country"
              label="Country"
              rules={[{ required: true, message: "Required" }]}
            >
              <Select
                showSearch
                options={COUNTRIES.map((c) => ({ value: c, label: c }))}
              />
            </Form.Item>
          </Col>
          <Col span={12}>
            <Form.Item
              name="employment_type"
              label="Employment Type"
              rules={[{ required: true, message: "Required" }]}
            >
              <Select options={EMPLOYMENT_TYPES.map((t) => ({ value: t, label: t }))} />
            </Form.Item>
          </Col>
        </Row>

        <Row gutter={16}>
          <Col span={12}>
            <Form.Item
              name="salary"
              label="Salary"
              rules={[
                { required: true, message: "Required" },
                { type: "number", min: 1, message: "Must be positive" },
              ]}
            >
              <InputNumber
                style={{ width: "100%" }}
                min={1}
                formatter={(v) => `${v}`.replace(/\B(?=(\d{3})+(?!\d))/g, ",")}
              />
            </Form.Item>
          </Col>
          <Col span={12}>
            <Form.Item
              name="currency"
              label="Currency"
              rules={[{ required: true, message: "Required" }]}
            >
              <Select options={CURRENCIES.map((c) => ({ value: c, label: c }))} />
            </Form.Item>
          </Col>
        </Row>

        <Row gutter={16}>
          <Col span={12}>
            <Form.Item
              name="hire_date_picker"
              label="Hire Date"
              rules={[{ required: true, message: "Required" }]}
            >
              <DatePicker style={{ width: "100%" }} />
            </Form.Item>
          </Col>
          <Col span={12}>
            <Form.Item name="years_of_experience" label="Years of Experience">
              <InputNumber style={{ width: "100%" }} min={0} max={50} step={0.5} />
            </Form.Item>
          </Col>
        </Row>
      </Form>
    </Modal>
  );
};

export default EmployeeForm;
