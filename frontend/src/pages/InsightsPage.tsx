import React, { useState } from "react";
import {
  Card,
  Col,
  Row,
  Statistic,
  Table,
  Select,
  Spin,
  Empty,
} from "antd";
import {
  TeamOutlined,
  DollarOutlined,
  ArrowUpOutlined,
  ArrowDownOutlined,
  GlobalOutlined,
} from "@ant-design/icons";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
  PieChart,
  Pie,
  Legend,
} from "recharts";
import { useQuery } from "@tanstack/react-query";
import { insightsApi } from "../api/insights";
import type { CountryStats } from "../types";

const fmt = (n: number) =>
  new Intl.NumberFormat("en-US", { style: "decimal", maximumFractionDigits: 0 }).format(n);

const COLORS = [
  "#1890ff", "#52c41a", "#fa8c16", "#f5222d", "#722ed1",
  "#13c2c2", "#eb2f96", "#fadb14", "#a0d911", "#2f54eb",
];

const InsightsPage: React.FC = () => {
  const [selectedCountry, setSelectedCountry] = useState<string | undefined>();
  const [jobTitlePageSize, setJobTitlePageSize] = useState(8);

  const { data: overview, isLoading: overviewLoading } = useQuery({
    queryKey: ["insights/overview"],
    queryFn: insightsApi.overview,
  });

  const { data: countriesData = [] } = useQuery({
    queryKey: ["insights/by-country"],
    queryFn: insightsApi.byCountry,
  });

  const { data: jobTitleData = [], isLoading: jobTitleLoading } = useQuery({
    queryKey: ["insights/by-country-detail", selectedCountry],
    queryFn: () =>
      selectedCountry ? insightsApi.byCountryDetail(selectedCountry) : Promise.resolve([]),
    enabled: Boolean(selectedCountry),
  });

  const { data: deptData = [] } = useQuery({
    queryKey: ["insights/by-department"],
    queryFn: insightsApi.byDepartment,
  });

  const { data: topEarners = [] } = useQuery({
    queryKey: ["insights/top-earners"],
    queryFn: () => insightsApi.topEarners(10),
  });

  const { data: salaryDist = [] } = useQuery({
    queryKey: ["insights/salary-distribution"],
    queryFn: insightsApi.salaryDistribution,
  });

  const { data: empTypeData = [] } = useQuery({
    queryKey: ["insights/by-employment-type"],
    queryFn: insightsApi.byEmploymentType,
  });

  const countryColumns = [
    { title: "Country", dataIndex: "country", key: "country" },
    { title: "Headcount", dataIndex: "headcount", key: "headcount", render: fmt },
    { title: "Min Salary", dataIndex: "min_salary", key: "min_salary", render: fmt },
    { title: "Avg Salary", dataIndex: "avg_salary", key: "avg_salary", render: fmt },
    { title: "Max Salary", dataIndex: "max_salary", key: "max_salary", render: fmt },
  ];

  const jobTitleColumns = [
    { title: "Job Title", dataIndex: "job_title", key: "job_title" },
    { title: "Headcount", dataIndex: "headcount", key: "headcount" },
    { title: "Avg Salary", dataIndex: "avg_salary", key: "avg_salary", render: fmt },
    { title: "Min Salary", dataIndex: "min_salary", key: "min_salary", render: fmt },
    { title: "Max Salary", dataIndex: "max_salary", key: "max_salary", render: fmt },
  ];

  const topEarnerColumns = [
    { title: "#", key: "rank", render: (_: unknown, __: unknown, idx: number) => idx + 1 },
    { title: "Name", dataIndex: "full_name", key: "full_name" },
    { title: "Job Title", dataIndex: "job_title", key: "job_title" },
    { title: "Department", dataIndex: "department", key: "department" },
    { title: "Country", dataIndex: "country", key: "country" },
    {
      title: "Salary",
      key: "salary",
      render: (_: unknown, row: { salary: number; currency: string }) =>
        `${row.currency} ${fmt(row.salary)}`,
    },
  ];

  return (
    <div>
      {/* Overview Cards */}
      {overviewLoading ? (
        <Spin />
      ) : (
        <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="Total Employees"
                value={overview?.total_employees}
                prefix={<TeamOutlined />}
                formatter={(v) => fmt(Number(v))}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="Average Salary"
                value={overview?.avg_salary}
                prefix={<DollarOutlined />}
                formatter={(v) => fmt(Number(v))}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="Highest Salary"
                value={overview?.max_salary}
                prefix={<ArrowUpOutlined style={{ color: "#52c41a" }} />}
                valueStyle={{ color: "#52c41a" }}
                formatter={(v) => fmt(Number(v))}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="Lowest Salary"
                value={overview?.min_salary}
                prefix={<ArrowDownOutlined style={{ color: "#fa8c16" }} />}
                valueStyle={{ color: "#fa8c16" }}
                formatter={(v) => fmt(Number(v))}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="Countries"
                value={overview?.total_countries}
                prefix={<GlobalOutlined />}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="Departments"
                value={overview?.total_departments}
                prefix={<TeamOutlined />}
              />
            </Card>
          </Col>
        </Row>
      )}

      {/* Country Stats Table + Bar Chart */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} lg={14}>
          <Card title="Salary by Country" size="small">
            <Table
              rowKey="country"
              columns={countryColumns}
              dataSource={countriesData}
              size="small"
              pagination={false}
              scroll={{ y: 300 }}
            />
          </Card>
        </Col>
        <Col xs={24} lg={10}>
          <Card title="Avg Salary by Country" size="small">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart
                data={countriesData}
                layout="vertical"
                margin={{ left: 10, right: 10 }}
              >
                <XAxis type="number" tickFormatter={fmt} />
                <YAxis type="category" dataKey="country" width={110} tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v: number) => fmt(v)} />
                <Bar dataKey="avg_salary" name="Avg Salary" radius={[0, 4, 4, 0]}>
                  {countriesData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>

      {/* Job Title Breakdown by Country */}
      <Card
        title="Average Salary by Job Title"
        size="small"
        style={{ marginBottom: 24 }}
        extra={
          <Select
            placeholder="Select a country"
            style={{ width: 180 }}
            allowClear
            options={countriesData.map((c: CountryStats) => ({
              value: c.country,
              label: c.country,
            }))}
            onChange={(v) => setSelectedCountry(v)}
          />
        }
      >
        {!selectedCountry ? (
          <Empty description="Select a country to see job title breakdown" />
        ) : jobTitleLoading ? (
          <Spin />
        ) : (
          <Table
            rowKey="job_title"
            columns={jobTitleColumns}
            dataSource={jobTitleData}
            size="small"
            pagination={{
              pageSize: jobTitlePageSize,
              showSizeChanger: true,
              pageSizeOptions: ["8", "10", "20", "50", "100"],
              onShowSizeChange: (_, size) => setJobTitlePageSize(size),
            }}
          />
        )}
      </Card>

      {/* Department Stats + Salary Distribution */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} lg={12}>
          <Card title="Avg Salary by Department" size="small">
            <ResponsiveContainer width="100%" height={320}>
              <BarChart data={deptData} layout="vertical" margin={{ left: 10, right: 10 }}>
                <XAxis type="number" tickFormatter={fmt} />
                <YAxis
                  type="category"
                  dataKey="department"
                  width={130}
                  tick={{ fontSize: 11 }}
                />
                <Tooltip formatter={(v: number) => fmt(v)} />
                <Bar dataKey="avg_salary" name="Avg Salary" radius={[0, 4, 4, 0]}>
                  {deptData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="Salary Distribution" size="small">
            <ResponsiveContainer width="100%" height={320}>
              <BarChart data={salaryDist} margin={{ left: 10, right: 10 }}>
                <XAxis dataKey="range" tick={{ fontSize: 11 }} />
                <YAxis tickFormatter={fmt} />
                <Tooltip />
                <Bar dataKey="count" name="Employees" fill="#1890ff" radius={[4, 4, 0, 0]}>
                  {salaryDist.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>

      {/* Employment Type + Top Earners */}
      <Row gutter={[16, 16]}>
        <Col xs={24} lg={8}>
          <Card title="By Employment Type" size="small">
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie
                  data={empTypeData}
                  dataKey="headcount"
                  nameKey="employment_type"
                  cx="50%"
                  cy="50%"
                  outerRadius={90}
                  label={({ employment_type, headcount }) =>
                    `${employment_type}: ${headcount}`
                  }
                  labelLine={false}
                >
                  {empTypeData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Legend />
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col xs={24} lg={16}>
          <Card title="Top 10 Earners" size="small">
            <Table
              rowKey="id"
              columns={topEarnerColumns}
              dataSource={topEarners}
              size="small"
              pagination={false}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default InsightsPage;
