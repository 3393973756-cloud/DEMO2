  def _parse_create_table(self, sql: str) -> Optional[TableInfo]:
        """解析 CREATE TABLE 语句"""
        try:
            # 匹配表名
            table_match = self.create_table_pattern.match(sql)
            if not table_match:
                return None

            table_name = table_match.group(1).strip('`')

            # 提取表定义部分
            table_start = sql.index('(')
            table_end = sql.rindex(')')

            if table_start >= table_end:
                return None

            table_def = sql[table_start + 1:table_end]

            table_info = TableInfo()
            table_info.name = table_name

            # 简单逐行解析
            lines = [line.strip() for line in table_def.split('\n') if line.strip()]

            for line in lines:
                line = line.rstrip(',')

                # 跳过约束定义但处理外键
                if 'FOREIGN KEY' in line.upper():
                    self._parse_foreign_key_simple(line, table_info)
                    continue
                elif any(keyword in line.upper() for keyword in [
                    'PRIMARY KEY', 'UNIQUE KEY', 'INDEX', 'KEY', 'CONSTRAINT'
                ]):
                    continue

                # 简单列解析
                column = self._parse_column_simple(line)
                if column:
                    table_info.columns.append(column)

            # 提取表注释
            table_info.comment = self._extract_table_comment(sql)

            # 识别主键
            table_info.primary_keys = [
                col.name for col in table_info.columns
                if col.primary_key
            ]

            return table_info

        except Exception as e:
            logger.error(f"解析 CREATE TABLE 失败: {str(e)}")
            return None

    def _parse_column_simple(self, line: str) -> Optional[ColumnInfo]:
        """简单列解析"""
        try:
            # 移除注释部分
            comment_pos = line.upper().find(' COMMENT ')
            if comment_pos != -1:
                comment_part = line[comment_pos:]
                line = line[:comment_pos]

            # 分割单词
            parts = line.strip().split()
            if len(parts) < 2:
                return None

            column = ColumnInfo()
            column.name = parts[0].strip('`')
            column.data_type = parts[1].upper()

            # 解析约束
            line_upper = line.upper()
            column.nullable = 'NOT NULL' not in line_upper
            column.primary_key = 'PRIMARY KEY' in line_upper
            column.auto_increment = 'AUTO_INCREMENT' in line_upper

            # 解析注释
            if comment_pos != -1:
                comment_match = re.search(r'COMMENT\s+[\'"]([^\'"]*)[\'"]', comment_part, re.IGNORECASE)
                if comment_match:
                    column.comment = comment_match.group(1)

            return column

        except Exception as e:
            logger.warning(f"简单列解析失败: {str(e)}, 行: {line}")
            return None

    def _parse_foreign_key_simple(self, line: str, table_info: TableInfo):
        """简单外键解析"""
        try:
            # 提取外键信息
            fk_match = re.search(r'FOREIGN\s+KEY\s*\(`?(\w+)`?\)\s*REFERENCES\s+`?(\w+)`?\s*\(`?(\w+)`?\)', line, re.IGNORECASE)
            if fk_match:
                table_info.foreign_keys.append({
                    'column_name': fk_match.group(1),
                    'reference_table': fk_match.group(2),
                    'reference_column': fk_match.group(3),
                    'on_delete': None
                })
        except Exception as e:
            logger.warning(f"外键解析失败: {str(e)}, 行: {line}")