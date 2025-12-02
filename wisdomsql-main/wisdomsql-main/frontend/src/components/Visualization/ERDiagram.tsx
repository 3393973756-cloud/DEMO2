import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Card, Button, Space, Typography, Select, Tooltip, Slider, Row, Col, message } from 'antd';
import { ZoomInOutlined, ZoomOutOutlined, ReloadOutlined, DownloadOutlined, SettingOutlined } from '@ant-design/icons';
import './ERDiagram.css';

const { Title, Text } = Typography;
const { Option } = Select;

interface Node {
  id: string;
  category: string;
  name: string;
  x: number;
  y: number;
  color?: string;
  shape?: string;
  isPrimaryKey?: boolean;
}

interface Link {
  source: string;
  target: string;
  type: string;
  label?: string;
}

interface ERData {
  success: boolean;
  message: string;
  nodes: Node[];
  links: Link[];
  tables?: any[];
}

interface ERDiagramProps {
  data: ERData | null;
  width?: number;
  height?: number;
  interactive?: boolean;
}

const ERDiagram: React.FC<ERDiagramProps> = ({
  data,
  width = 800,
  height = 600,
  interactive = true
}) => {
  const svgRef = useRef<SVGSVGElement>(null);
  const [scale, setScale] = useState(1);
  const [offset, setOffset] = useState({ x: 0, y: 0 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const [layoutAlgorithm, setLayoutAlgorithm] = useState('force-directed');
  const [showGrid, setShowGrid] = useState(true);
  const [nodeSize, setNodeSize] = useState(60);
  const [linkWidth, setLinkWidth] = useState(2);

  // 节点颜色配置
  const nodeColors = {
    'Entity': '#1890ff',
    'Attribute': '#52c41a',
    'Relationship': '#fa8c16',
    'default': '#722ed1'
  };

  // 应用力导向布局
  const applyForceLayout = useCallback((nodes: Node[], links: Link[]) => {
    if (!nodes.length) return nodes;

    const newNodes = [...nodes];
    const centerX = width / 2;
    const centerY = height / 2;

    // 简单的力导向布局算法
    for (let i = 0; i < 50; i++) {
      // 排斥力 - 节点之间相互排斥
      for (let j = 0; j < newNodes.length; j++) {
        for (let k = j + 1; k < newNodes.length; k++) {
          const dx = newNodes[k].x - newNodes[j].x;
          const dy = newNodes[k].y - newNodes[j].y;
          const distance = Math.sqrt(dx * dx + dy * dy) || 1;
          const force = 1000 / (distance * distance);

          const fx = (dx / distance) * force;
          const fy = (dy / distance) * force;

          newNodes[j].x -= fx;
          newNodes[j].y -= fy;
          newNodes[k].x += fx;
          newNodes[k].y += fy;
        }
      }

      // 吸引力 - 连接的节点相互吸引
      links.forEach(link => {
        const source = newNodes.find(n => n.id === link.source);
        const target = newNodes.find(n => n.id === link.target);

        if (source && target) {
          const dx = target.x - source.x;
          const dy = target.y - source.y;
          const distance = Math.sqrt(dx * dx + dy * dy) || 1;
          const force = (distance - 150) * 0.1;

          const fx = (dx / distance) * force;
          const fy = (dy / distance) * force;

          source.x += fx;
          source.y += fy;
          target.x -= fx;
          target.y -= fy;
        }
      });

      // 向中心的吸引力
      newNodes.forEach(node => {
        const dx = centerX - node.x;
        const dy = centerY - node.y;
        node.x += dx * 0.01;
        node.y += dy * 0.01;
      });
    }

    return newNodes;
  }, [width, height]);

  // 应用层次布局
  const applyHierarchicalLayout = useCallback((nodes: Node[], links: Link[]) => {
    if (!nodes.length) return nodes;

    const newNodes = [...nodes];
    const entities = newNodes.filter(n => n.category === 'Entity');
    const attributes = newNodes.filter(n => n.category === 'Attribute');
    const relationships = newNodes.filter(n => n.category === 'Relationship');

    // 实体节点放在中间层次
    const entityY = height / 2;
    entities.forEach((entity, index) => {
      entity.x = (width / (entities.length + 1)) * (index + 1);
      entity.y = entityY;
    });

    // 属性节点放在围绕实体的位置
    attributes.forEach((attr, index) => {
      const entityName = attr.id.split('_')[0];
      const entity = entities.find(e => e.id === entityName);
      if (entity) {
        const angle = (2 * Math.PI * index) / attributes.filter(a => a.id.startsWith(entityName)).length;
        attr.x = entity.x + Math.cos(angle) * 120;
        attr.y = entity.y + Math.sin(angle) * 120;
      } else {
        attr.x = (width / (attributes.length + 1)) * (index + 1);
        attr.y = height / 4;
      }
    });

    // 关系节点放在实体之间
    relationships.forEach((rel, index) => {
      const parts = rel.id.split('-');
      const sourceEntity = parts[0];
      const targetEntity = parts[2];
      const source = entities.find(e => e.id === sourceEntity);
      const target = entities.find(e => e.id === targetEntity);

      if (source && target) {
        rel.x = (source.x + target.x) / 2;
        rel.y = (source.y + target.y) / 2;
      } else {
        rel.x = width / 2;
        rel.y = height * 3 / 4;
      }
    });

    return newNodes;
  }, [width, height]);

  // 初始化节点位置
  const initializeNodes = useCallback((nodes: Node[]) => {
    if (!nodes.length) return nodes;

    const newNodes = [...nodes];
    const centerX = width / 2;
    const centerY = height / 2;
    const radius = Math.min(width, height) * 0.3;

    // 如果节点已有位置，保持不变
    const hasPosition = nodes.some(node => node.x !== 0 || node.y !== 0);

    if (!hasPosition) {
      newNodes.forEach((node, index) => {
        const angle = (2 * Math.PI * index) / newNodes.length;
        node.x = centerX + radius * Math.cos(angle);
        node.y = centerY + radius * Math.sin(angle);
      });
    }

    return newNodes;
  }, [width, height]);

  // 应用布局算法
  const applyLayout = useCallback((nodes: Node[], links: Link[]) => {
    let newNodes = initializeNodes(nodes);

    switch (layoutAlgorithm) {
      case 'force-directed':
        newNodes = applyForceLayout(newNodes, links);
        break;
      case 'hierarchical':
        newNodes = applyHierarchicalLayout(newNodes, links);
        break;
      case 'circular':
        // 圆形布局
        const centerX = width / 2;
        const centerY = height / 2;
        const radius = Math.min(width, height) * 0.35;
        newNodes.forEach((node, index) => {
          const angle = (2 * Math.PI * index) / newNodes.length;
          node.x = centerX + radius * Math.cos(angle);
          node.y = centerY + radius * Math.sin(angle);
        });
        break;
      default:
        break;
    }

    return newNodes;
  }, [width, height, layoutAlgorithm, initializeNodes, applyForceLayout, applyHierarchicalLayout]);

  const [processedData, setProcessedData] = useState<{
    nodes: Node[];
    links: Link[];
  }>({ nodes: [], links: [] });

  // 处理数据变化
  useEffect(() => {
    if (data && data.nodes && data.links) {
      const processedNodes = applyLayout(data.nodes, data.links);
      setProcessedData({
        nodes: processedNodes,
        links: data.links
      });
    }
  }, [data, applyLayout]);

  // 缩放功能
  const handleZoomIn = () => {
    setScale(prev => Math.min(prev + 0.1, 3));
  };

  const handleZoomOut = () => {
    setScale(prev => Math.max(prev - 0.1, 0.3));
  };

  const handleReset = () => {
    setScale(1);
    setOffset({ x: 0, y: 0 });
  };

  // 拖拽功能
  const handleMouseDown = (e: React.MouseEvent<SVGSVGElement>) => {
    if (!interactive) return;
    setIsDragging(true);
    setDragStart({ x: e.clientX - offset.x, y: e.clientY - offset.y });
  };

  const handleMouseMove = (e: React.MouseEvent<SVGSVGElement>) => {
    if (!isDragging || !interactive) return;
    setOffset({
      x: e.clientX - dragStart.x,
      y: e.clientY - dragStart.y
    });
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  // 导出 SVG
  const handleExport = () => {
    if (!svgRef.current) return;

    const svgData = new XMLSerializer().serializeToString(svgRef.current);
    const svgBlob = new Blob([svgData], { type: 'image/svg+xml;charset=utf-8' });
    const svgUrl = URL.createObjectURL(svgBlob);

    const downloadLink = document.createElement('a');
    downloadLink.href = svgUrl;
    downloadLink.download = 'er-diagram.svg';
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);

    URL.revokeObjectURL(svgUrl);
    message.success('E-R 图已导出');
  };

  // 获取节点形状
  const getNodeShape = (node: Node) => {
    switch (node.category) {
      case 'Entity':
        return 'rect';
      case 'Attribute':
        return node.isPrimaryKey ? 'diamond' : 'ellipse';
      case 'Relationship':
        return 'diamond';
      default:
        return 'circle';
    }
  };

  // 获取节点颜色
  const getNodeColor = (node: Node) => {
    return node.color || nodeColors[node.category] || nodeColors.default;
  };

  if (!data || !data.nodes.length) {
    return (
      <Card>
        <div style={{ textAlign: 'center', padding: '50px' }}>
          <Text type="secondary">暂无 E-R 图数据</Text>
        </div>
      </Card>
    );
  }

  return (
    <Card
      className="er-diagram-container"
      title={
        <div className="diagram-header">
          <Title level={4} style={{ margin: 0 }}>
            🎨 E-R 图可视化
          </Title>
          <Space>
            <Select
              value={layoutAlgorithm}
              onChange={setLayoutAlgorithm}
              style={{ width: 120 }}
            >
              <Option value="force-directed">力导向</Option>
              <Option value="hierarchical">层次布局</Option>
              <Option value="circular">圆形布局</Option>
            </Select>
          </Space>
        </div>
      }
      extra={
        <Space>
          <Tooltip title="放大">
            <Button icon={<ZoomInOutlined />} onClick={handleZoomIn} size="small" />
          </Tooltip>
          <Tooltip title="缩小">
            <Button icon={<ZoomOutOutlined />} onClick={handleZoomOut} size="small" />
          </Tooltip>
          <Tooltip title="重置">
            <Button icon={<ReloadOutlined />} onClick={handleReset} size="small" />
          </Tooltip>
          <Tooltip title="导出">
            <Button icon={<DownloadOutlined />} onClick={handleExport} size="small" />
          </Tooltip>
        </Space>
      }
    >
      {/* 控制面板 */}
      <div className="diagram-controls">
        <Row gutter={16} align="middle">
          <Col span={4}>
            <Text>缩放: {(scale * 100).toFixed(0)}%</Text>
          </Col>
          <Col span={6}>
            <Text>节点大小:</Text>
            <Slider
              min={20}
              max={100}
              value={nodeSize}
              onChange={setNodeSize}
              style={{ marginLeft: 8 }}
            />
          </Col>
          <Col span={6}>
            <Text>连线粗细:</Text>
            <Slider
              min={1}
              max={5}
              value={linkWidth}
              onChange={setLinkWidth}
              style={{ marginLeft: 8 }}
            />
          </Col>
        </Row>
      </div>

      {/* SVG 图表 */}
      <div className="diagram-canvas">
        <svg
          ref={svgRef}
          width={width}
          height={height}
          className={`er-diagram-svg ${isDragging ? 'dragging' : ''}`}
          onMouseDown={handleMouseDown}
          onMouseMove={handleMouseMove}
          onMouseUp={handleMouseUp}
          onMouseLeave={handleMouseUp}
        >
          <defs>
            {/* 箭头标记 */}
            <marker
              id="arrowhead"
              markerWidth="10"
              markerHeight="10"
              refX="9"
              refY="3"
              orient="auto"
            >
              <polygon
                points="0 0, 10 3, 0 6"
                fill="#666"
              />
            </marker>

            {/* 阴影效果 */}
            <filter id="node-shadow">
              <feDropShadow dx="2" dy="2" stdDeviation="3" floodOpacity="0.2"/>
            </filter>
          </defs>

          <g transform={`translate(${offset.x}, ${offset.y}) scale(${scale})`}>
            {/* 网格背景 */}
            {showGrid && (
              <g className="grid">
                {Array.from({ length: Math.ceil(width / 20) }, (_, i) => (
                  <line
                    key={`v-${i}`}
                    x1={i * 20}
                    y1={0}
                    x2={i * 20}
                    y2={height}
                    stroke="#f0f0f0"
                    strokeWidth="1"
                  />
                ))}
                {Array.from({ length: Math.ceil(height / 20) }, (_, i) => (
                  <line
                    key={`h-${i}`}
                    x1={0}
                    y1={i * 20}
                    x2={width}
                    y2={i * 20}
                    stroke="#f0f0f0"
                    strokeWidth="1"
                  />
                ))}
              </g>
            )}

            {/* 连接线 */}
            {processedData.links.map((link, index) => {
              const sourceNode = processedData.nodes.find(n => n.id === link.source);
              const targetNode = processedData.nodes.find(n => n.id === link.target);

              if (!sourceNode || !targetNode) return null;

              return (
                <g key={`link-${index}`}>
                  <line
                    x1={sourceNode.x}
                    y1={sourceNode.y}
                    x2={targetNode.x}
                    y2={targetNode.y}
                    stroke="#666"
                    strokeWidth={linkWidth}
                    strokeDasharray={link.type === 'attribute' ? '5,5' : 'none'}
                    markerEnd="url(#arrowhead)"
                  />
                  {link.label && (
                    <text
                      x={(sourceNode.x + targetNode.x) / 2}
                      y={(sourceNode.y + targetNode.y) / 2}
                      textAnchor="middle"
                      fontSize="12"
                      fill="#666"
                    >
                      {link.label}
                    </text>
                  )}
                </g>
              );
            })}

            {/* 节点 */}
            {processedData.nodes.map((node) => {
              const shape = getNodeShape(node);
              const color = getNodeColor(node);
              const size = nodeSize;

              return (
                <g key={`node-${node.id}`} className="node-group">
                  {shape === 'rect' && (
                    <rect
                      x={node.x - size / 2}
                      y={node.y - size / 2}
                      width={size}
                      height={size}
                      fill={color}
                      stroke="#fff"
                      strokeWidth="2"
                      rx="8"
                      filter="url(#node-shadow)"
                    />
                  )}
                  {shape === 'ellipse' && (
                    <ellipse
                      cx={node.x}
                      cy={node.y}
                      rx={size / 2}
                      ry={size / 3}
                      fill={color}
                      stroke="#fff"
                      strokeWidth="2"
                      filter="url(#node-shadow)"
                    />
                  )}
                  {shape === 'diamond' && (
                    <polygon
                      points={`${node.x},${node.y - size / 2} ${node.x + size / 2},${node.y} ${node.x},${node.y + size / 2} ${node.x - size / 2},${node.y}`}
                      fill={color}
                      stroke="#fff"
                      strokeWidth="2"
                      filter="url(#node-shadow)"
                    />
                  )}

                  <text
                    x={node.x}
                    y={node.y}
                    textAnchor="middle"
                    dominantBaseline="middle"
                    fontSize="12"
                    fill="white"
                    fontWeight="bold"
                    pointerEvents="none"
                  >
                    {node.name}
                  </text>

                  {node.isPrimaryKey && (
                    <text
                      x={node.x + size / 3}
                      y={node.y - size / 3}
                      fontSize="16"
                      fill="#ff4d4f"
                      pointerEvents="none"
                    >
                      🔑
                    </text>
                  )}
                </g>
              );
            })}
          </g>
        </svg>
      </div>
    </Card>
  );
};

export default ERDiagram;