import React, { useState } from "react";
import { Layout, Menu, Typography } from "antd";
import {
  TeamOutlined,
  BarChartOutlined,
  DollarOutlined,
} from "@ant-design/icons";
import { useNavigate, useLocation } from "react-router-dom";

const { Header, Sider, Content } = Layout;

interface AppLayoutProps {
  children: React.ReactNode;
}

const AppLayout: React.FC<AppLayoutProps> = ({ children }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);

  const selectedKey = location.pathname.startsWith("/insights")
    ? "insights"
    : "employees";

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider
        collapsible
        collapsed={collapsed}
        onCollapse={setCollapsed}
        theme="dark"
        width={220}
      >
        <div
          style={{
            height: 64,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 8,
            borderBottom: "1px solid rgba(255,255,255,0.1)",
          }}
        >
          <DollarOutlined style={{ color: "#1890ff", fontSize: 22 }} />
          {!collapsed && (
            <Typography.Text strong style={{ color: "#fff", fontSize: 15 }}>
              Salary Management
            </Typography.Text>
          )}
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[selectedKey]}
          style={{ marginTop: 8 }}
          items={[
            {
              key: "employees",
              icon: <TeamOutlined />,
              label: "Employees",
              onClick: () => navigate("/employees"),
            },
            {
              key: "insights",
              icon: <BarChartOutlined />,
              label: "Insights",
              onClick: () => navigate("/insights"),
            },
          ]}
        />
      </Sider>

      <Layout>
        <Header
          style={{
            background: "#fff",
            padding: "0 24px",
            display: "flex",
            alignItems: "center",
            borderBottom: "1px solid #f0f0f0",
          }}
        >
          <Typography.Title level={4} style={{ margin: 0 }}>
            {selectedKey === "insights" ? "Salary Insights" : "Employee Management"}
          </Typography.Title>
        </Header>

        <Content style={{ margin: 24, minHeight: 280 }}>{children}</Content>
      </Layout>
    </Layout>
  );
};

export default AppLayout;
