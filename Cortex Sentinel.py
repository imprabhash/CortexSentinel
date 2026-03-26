import streamlit as st
import pandas as pd
import json
from snowflake.snowpark.context import get_active_session

session = get_active_session()

st.html("""
<style>
    [data-testid="stHorizontalBlock"] p,
    [data-testid="stHorizontalBlock"] .stMarkdown {
        font-size: 0.8rem;
    }
</style>
""")

st.title("Snowflake Admin & Data Governance Tool")

page = st.sidebar.selectbox(
    "Select Module",
    ["PII Detection & Masking", "SCD Historical Data Generator"]
)

def run_sql(query):
    try:
        result = session.sql(query).collect()
        return pd.DataFrame(result) if result else pd.DataFrame()
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None

# if page == "User Management":
#     st.header("User Management")
    
#     tab1, tab2, tab3 = st.tabs(["Create User", "Delete User", "Security Audit"])
    
#     with tab1:
#         st.subheader("Create New User")
#         new_username = st.text_input("Username", key="new_user")
#         new_password = st.text_input("Password", type="password", key="new_pass")
#         new_email = st.text_input("Email", key="new_email")
#         default_role = st.text_input("Default Role (optional)", key="def_role")
#         default_warehouse = st.text_input("Default Warehouse (optional)", key="def_wh")
        
#         if st.button("Create User"):
#             if new_username and new_password:
#                 sql = f"CREATE USER {new_username} PASSWORD = '{new_password}' MUST_CHANGE_PASSWORD = TRUE"
#                 if new_email:
#                     sql += f" EMAIL = '{new_email}'"
#                 if default_role:
#                     sql += f" DEFAULT_ROLE = {default_role}"
#                 if default_warehouse:
#                     sql += f" DEFAULT_WAREHOUSE = {default_warehouse}"
#                 result = run_sql(sql)
#                 if result is not None:
#                     st.success(f"User {new_username} created successfully!")
#             else:
#                 st.warning("Please provide username and password")
        
#     with tab2:
#         st.subheader("Delete User")
#         users_df = run_sql("SHOW USERS")
#         if users_df is not None and not users_df.empty:
#             user_list = users_df['name'].tolist()
#             user_to_delete = st.selectbox("Select User to Delete", user_list)
            
#             if st.button("Delete User", type="primary"):
#                 result = run_sql(f"DROP USER {user_to_delete}")
#                 if result is not None:
#                     st.success(f"User {user_to_delete} deleted successfully!")
#                     st.rerun()

    
#     with tab3:
#         st.subheader("Inactive Users")
        
#         if 'reminder_counts' not in st.session_state:
#             st.session_state['reminder_counts'] = {}
        
#         users_df = run_sql("SHOW USERS")
        
#         if users_df is not None and not users_df.empty:
#             inactive_users = []


#             for _, user in users_df.iterrows():
#                 username = user.get('name', '')
#                 email = user.get('email', 'N/A')
#                 last_login = user.get('last_success_login')
#                 created_on = user.get('created_on')
#                 disabled = str(user.get('disabled', 'false')).lower() == 'true'
                
#                 if disabled:
#                     continue
                
#                 last_login_str = str(last_login) if last_login else ''
                
#                 if not last_login_str or last_login_str in ['', 'None', 'null', 'NaT']:
#                     inactive_users.append({
#                         'Username': username,
#                         'Last Login': 'Never',
#                         'Created On': created_on,
#                         'Status': 'Never logged in',
#                         'Email': email if email else 'N/A',
#                         'Reminders Sent': st.session_state['reminder_counts'].get(username, 0)
#                     })
#                 else:
#                     try:
#                         last_login_dt = pd.to_datetime(last_login)
#                         hours_since_login = (pd.Timestamp.now() - pd.Timestamp(last_login_dt)).total_seconds() / 3600
#                         if hours_since_login > 2:
#                             inactive_users.append({
#                                 'Username': username,
#                                 'Last Login': last_login,
#                                 'Created On': created_on,
#                                 'Status': f'Inactive {round(hours_since_login, 1)} hours',
#                                 'Email': email if email else 'N/A',
#                                 'Reminders Sent': st.session_state['reminder_counts'].get(username, 0)
#                             })
#                     except:
#                         pass 
            
#             st.metric("Inactive Users", len(inactive_users))
            
#             if inactive_users:
#                 inactive_df = pd.DataFrame(inactive_users)
#                 st.dataframe(inactive_df, hide_index=True)
                
#                 selected_users = st.multiselect("Select users to remind", 
#                                                 [u['Username'] for u in inactive_users])
                
#                 col1, col2 = st.columns(2)

#                 with col1:
#                     if st.button("Send Reminder"):
#                         if not selected_users:
#                             st.warning("Please select users to remind")
#                         else:
#                             results = []
#                             for username in selected_users:
#                                 user_email = next((u['Email'] for u in inactive_users if u['Username'] == username), None)
#                                 reminder_count = st.session_state['reminder_counts'].get(username, 0) + 1
                                
#                                 if user_email and user_email != 'N/A':
#                                     email_sql = f"""
#                                     CALL SYSTEM$SEND_EMAIL(
#                                         'security_notifications',
#                                         '{user_email}',
#                                         'Account Inactivity Notice',
#                                         'Dear {username},

# Your Snowflake account has been inactive. Please log in to keep your account active.

# This is reminder #{reminder_count}. After 5 reminders, your account will be deactivated.

# Best regards,
# Security Team'
#                                     )
#                                     """
#                                     result = run_sql(email_sql)
#                                     if result is not None:
#                                         results.append({'User': username, 'Email': user_email, 'Status': 'Sent'})
#                                         st.session_state['reminder_counts'][username] = reminder_count
#                                     else:
#                                         results.append({'User': username, 'Email': user_email, 'Status': 'Failed'})
#                                 else:
#                                     results.append({'User': username, 'Email': 'N/A', 'Status': 'No email configured'})
#                                     st.session_state['reminder_counts'][username] = reminder_count
                            
#                             st.subheader("Email Results")
#                             results_df = pd.DataFrame(results)
#                             st.dataframe(results_df, hide_index=True)
                            
#                             sent_count = len([r for r in results if r['Status'] == 'Sent'])
#                             failed_count = len([r for r in results if r['Status'] == 'Failed'])
#                             no_email_count = len([r for r in results if r['Status'] == 'No email configured'])
                            
#                             col_a, col_b, col_c = st.columns(3)
#                             col_a.metric("Sent", sent_count)
#                             col_b.metric("Failed", failed_count)
#                             col_c.metric("No Email", no_email_count)
                            
#                             if sent_count > 0:
#                                 st.success(f"Successfully sent {sent_count} reminder(s)!")
#                             if failed_count > 0:
#                                 st.error(f"{failed_count} email(s) failed. Check notification integration.")
#                             if no_email_count > 0:
#                                 st.warning(f"{no_email_count} user(s) have no email configured.")
                
#                 with col2:
#                     over_limit = [u['Username'] for u in inactive_users if u['Reminders Sent'] >= 5]
#                     if over_limit:
#                         st.warning(f"{len(over_limit)} user(s) exceeded 5 reminders")
#                         if st.button("Deactivate Over-Limit Users", type="primary"):
#                             for username in over_limit:
#                                 run_sql(f"ALTER USER {username} SET DISABLED = TRUE")
#                             st.success(f"Deactivated {len(over_limit)} user(s)")
#                             st.rerun()
#             else:
#                 st.success("All users are active!")


if page == "PII Detection & Masking":
    st.header("PII Detection & Masking")

    st.subheader("Detect PII in Table")
    
    databases_df = run_sql("SHOW DATABASES")
    db_list = databases_df['name'].tolist() if databases_df is not None and not databases_df.empty else []
    
    col1, col2, col3 = st.columns(3)
    with col1:
        database = st.selectbox("Database", options=[""] + db_list, key="pii_db")
    
    schema_list = []
    if database:
        schemas_df = run_sql(f"SHOW SCHEMAS IN DATABASE {database}")
        schema_list = schemas_df['name'].tolist() if schemas_df is not None and not schemas_df.empty else []
    
    with col2:
        schema = st.selectbox("Schema", options=[""] + schema_list, key="pii_schema")
    
    table_list = []
    if database and schema:
        tables_df = run_sql(f"SHOW TABLES IN {database}.{schema}")
        views_df = run_sql(f"SHOW VIEWS IN {database}.{schema}")
        table_list = []
        if tables_df is not None and not tables_df.empty:
            table_list.extend(tables_df['name'].tolist())
        if views_df is not None and not views_df.empty:
            table_list.extend(views_df['name'].tolist())
    
    with col3:
        table = st.selectbox("Table/View", options=[""] + sorted(table_list), key="pii_table")

    if st.button("Classify Table"):
        if database and schema and table:
            full_table_name = f"{database}.{schema}.{table}"
            st.info(f"Running classification on {full_table_name}...")
            result = run_sql(f"CALL SYSTEM$CLASSIFY('{full_table_name}', {{'auto_tag': false}})")
            if result is not None and not result.empty:

                try:
                    json_result = result.iloc[0, 0]
                    parsed = json.loads(json_result)
                    if 'classification_result' in parsed:
                        parsed = parsed['classification_result']
                    pii_data = []
                    for col_name, col_info in parsed.items():
                        if 'recommendation' in col_info and col_info['recommendation']:
                            rec = col_info['recommendation']
                            pii_data.append({
                                'Column': col_name,
                                'Semantic Category': rec.get('semantic_category', 'N/A'),
                                'Privacy Category': rec.get('privacy_category', 'N/A'),
                                'Confidence': rec.get('confidence', 'N/A')
                            })

                    st.session_state['mask_status'] = {}
                    st.session_state['check_policies'] = True
                    st.session_state['pii_data'] = pii_data
                    st.session_state['pii_table_info'] = {'db': database, 'schema': schema, 'table': table}
                except Exception as e:
                    st.error(f"Error parsing results: {str(e)}")
        else:
            st.warning("Please select database, schema, and table")

    if st.session_state.get('pii_data') and st.session_state.get('pii_table_info'):
        pii_data = st.session_state['pii_data']
        info = st.session_state['pii_table_info']

        if 'mask_status' not in st.session_state:
            st.session_state['mask_status'] = {}

        if st.session_state.get('check_policies', True):
            policy_df = run_sql(f"SELECT POLICY_NAME, REF_COLUMN_NAME FROM TABLE(INFORMATION_SCHEMA.POLICY_REFERENCES(REF_ENTITY_NAME => '{info['db']}.{info['schema']}.{info['table']}', REF_ENTITY_DOMAIN => 'TABLE'))")
            if policy_df is not None and not policy_df.empty:
                for _, p in policy_df.iterrows():
                    st.session_state['mask_status'][p['REF_COLUMN_NAME']] = p['POLICY_NAME']
            st.session_state['check_policies'] = False

        if pii_data:
            st.success(f"Classification complete! Found {len(pii_data)} PII columns")
            header_cols = st.columns([2, 1.8, 1.8, 1.2, 1.8, 1, 1, 1])
            header_cols[0].markdown("**Column**")
            header_cols[1].markdown("**Semantic**")
            header_cols[2].markdown("**Privacy**")
            header_cols[3].markdown("**Confidence**")
            header_cols[4].markdown("**Status**")
            header_cols[5].markdown("**Full**")
            header_cols[6].markdown("**Partial**")
            header_cols[7].markdown("**SHA2**")

            for i, row in enumerate(pii_data):
                c = st.columns([2, 1.8, 1.8, 1.2, 1.8, 1, 1, 1])
                c[0].write(row['Column'])
                c[1].write(row['Semantic Category'])
                c[2].write(row['Privacy Category'])
                c[3].write(row['Confidence'])

                status = st.session_state['mask_status'].get(row['Column'])
                if status:
                    c[4].success("Masked", icon=":material/lock:")
                else:
                    c[4].warning("Unmasked", icon=":material/lock_open:")

                for j, (label, mtype) in enumerate([(":material/visibility_off:", "Full"), (":material/password:", "Partial"), (":material/tag:", "SHA2")]):
                    if c[5 + j].button(label, key=f"mask_{i}_{j}", disabled=status is not None):
                        col_name = row['Column']
                        db, sch, tbl = info['db'], info['schema'], info['table']
                        policy_name = f"{col_name}_mask_policy"
                        ct = run_sql(f"SELECT DATA_TYPE FROM {db}.INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA='{sch}' AND TABLE_NAME='{tbl}' AND COLUMN_NAME='{col_name}'")
                        if ct is not None and not ct.empty:
                            col_type = ct.iloc[0, 0]
                            is_text = 'CHAR' in col_type.upper() or 'TEXT' in col_type.upper()
                            if mtype == "Full":
                                mask_expr = "'***MASKED***'" if is_text else "NULL"
                            elif mtype == "Partial":
                                mask_expr = "CONCAT('***', RIGHT(val, 4))"
                            else:
                                mask_expr = "SHA2(val)"
                            run_sql(f"CREATE OR REPLACE MASKING POLICY {db}.{sch}.{policy_name} AS (val {col_type}) RETURNS {col_type} -> CASE WHEN IS_ROLE_IN_SESSION('ACCOUNTADMIN') THEN val ELSE {mask_expr} END")
                            res = run_sql(f"ALTER TABLE {db}.{sch}.{tbl} MODIFY COLUMN {col_name} SET MASKING POLICY {db}.{sch}.{policy_name}")
                            if res is not None:
                                st.session_state['mask_status'][col_name] = policy_name
                                st.toast(f"{mtype} mask applied to {col_name}!")
                                st.rerun()
                        else:
                            st.error(f"Could not determine data type for {col_name}")
        else:
            st.info("No PII detected in this table")

                
elif page == "SCD Historical Data Generator":
    st.header("SCD Historical Data Generator")
    st.caption("Point-in-Time (PIT) SCD Type 2 with multi-table temporal joins")

    if 'num_joins' not in st.session_state:
        st.session_state['num_joins'] = 1

    st.subheader("Target")
    tc1, tc2, tc3 = st.columns(3)
    target_db = tc1.text_input("Database", key="scd_db")
    target_schema = tc2.text_input("Schema", key="scd_schema")
    target_table = tc3.text_input("Table Name", key="scd_table")

    st.subheader("Source")
    sc1, sc2 = st.columns(2)
    with sc1:
        main_table = st.text_input("Main Table", placeholder="DB.SCHEMA.TABLE", key="scd_main")
        main_alias = st.text_input("Main Alias", value="a", key="scd_alias")
    with sc2:
        pk_input = st.text_input("Primary Keys", help="Comma-separated", key="scd_pk")
        ts_col = st.text_input("Timestamp Column", value="_META_SLT_ACTION_TIMESTAMP", key="scd_ts")

    st.subheader("Joins")
    bc1, bc2 = st.columns(2)
    if bc1.button(":material/add: Add Join"):
        st.session_state['num_joins'] += 1
        st.rerun()
    if bc2.button(":material/remove: Remove Join") and st.session_state['num_joins'] > 0:
        st.session_state['num_joins'] -= 1
        st.rerun()

    joins = []
    for i in range(st.session_state['num_joins']):
        with st.expander(f"Join {i+1}", expanded=True):
            j1, j2 = st.columns(2)
            jtbl = j1.text_input("Table", key=f"jt_{i}", placeholder="DB.SCHEMA.TABLE")
            jalias = j1.text_input("Alias", key=f"ja_{i}", value=chr(98+i))
            jtype = j2.selectbox("Type", ["left", "inner"], key=f"jty_{i}")
            jcond = j2.text_input("ON condition", key=f"jc_{i}", placeholder=f"a.id = {chr(98+i)}.id")
            jfilt = st.text_input("WHERE filter (optional)", key=f"jf_{i}")
            if jtbl and jcond:
                joins.append({'table': jtbl, 'alias': jalias, 'type': jtype, 'cond': jcond, 'filter': jfilt})

    st.subheader("Output Columns")
    col_text = st.text_area(
        "One per line: alias.col or alias.col::TYPE AS name",
        height=150,
        placeholder=f"a.name\na.status\nb.amount::NUMBER(18,2) AS total_amount",
        key="scd_cols"
    )

    st.divider()

    pk_cols = [c.strip() for c in pk_input.split(',') if c.strip()] if pk_input else []
    out_cols = [c.strip() for c in col_text.strip().split('\n') if c.strip()] if col_text else []

    def col_expr(col_str):
        upper = col_str.upper()
        if ' AS ' in upper:
            idx = upper.index(' AS ')
            return col_str[:idx].strip()
        return col_str

    def build_scd_sql():
        all_aliases = [main_alias] + [j['alias'] for j in joins]
        cte_names = [f"{a}_dates" for a in all_aliases]
        pk_part = ", ".join([f"pk_dates.{pk}" for pk in pk_cols])
        lines = []

        lines.append(f"CREATE OR REPLACE TABLE {target_db}.{target_schema}.{target_table} AS")
        lines.append("WITH")
        lines.append("")

        lines.append(f"{cte_names[0]} AS (")
        lines.append(f"    SELECT")
        for pk in pk_cols:
            lines.append(f"        {pk},")
        lines.append(f"        {ts_col} AS last_modified_on")
        lines.append(f"    FROM {main_table} {main_alias}")
        lines.append(f"    WHERE TRUE")
        for j in joins:
            if j['type'] == 'inner':
                lines.append(f"        AND {ts_col} >= (SELECT MIN({j['alias']}.{ts_col}) FROM {j['table']} {j['alias']} WHERE {j['cond']})")
        lines.append("),")
        lines.append("")

        for idx, j in enumerate(joins):
            lines.append(f"{cte_names[idx+1]} AS (")
            lines.append(f"    SELECT")
            for pk in pk_cols:
                lines.append(f"        {main_alias}.{pk},")
            lines.append(f"        {j['alias']}.{ts_col} AS last_modified_on")
            lines.append(f"    FROM {main_table} {main_alias}")
            lines.append(f"    {j['type'].upper()} JOIN {j['table']} {j['alias']}")
            lines.append(f"        ON {j['cond']}")
            lines.append(f"    WHERE TRUE")
            if j['type'] == 'inner':
                lines.append(f"        AND last_modified_on >= (SELECT MIN({main_alias}.{ts_col}) FROM {main_table} {main_alias} WHERE {j['cond']})")
            if j.get('filter'):
                lines.append(f"        AND {j['filter']}")
            lines.append("),")
            lines.append("")

        lines.append("stg_pk_dates_union AS (")
        for idx, name in enumerate(cte_names):
            prefix = "    " if idx == 0 else "    "
            lines.append(f"    SELECT * FROM {name}")
            if idx < len(cte_names) - 1:
                lines.append("    UNION")
        lines.append("),")
        lines.append("")

        lines.append("stg_pit AS (")
        lines.append("    SELECT DISTINCT")
        for pk in pk_cols:
            lines.append(f"        pk_dates.{pk},")
        lines.append("        pk_dates.last_modified_on,")
        for idx, name in enumerate(cte_names):
            comma = "," if idx < len(cte_names) - 1 else ""
            lines.append(f"        MAX({name}.last_modified_on) OVER (")
            lines.append(f"            PARTITION BY {pk_part}")
            lines.append(f"            ORDER BY pk_dates.last_modified_on")
            lines.append(f"        ) AS last_modified_on_{idx+1}{comma}")
        lines.append("    FROM stg_pk_dates_union pk_dates")
        for name in cte_names:
            pk_join = " AND ".join([f"{name}.{pk} = pk_dates.{pk}" for pk in pk_cols])
            lines.append(f"    LEFT JOIN {name}")
            lines.append(f"        ON {pk_join}")
            lines.append(f"        AND {name}.last_modified_on = pk_dates.last_modified_on")
        lines.append("),")
        lines.append("")

        lines.append("stg_pseudo_change AS (")
        lines.append("    SELECT DISTINCT")
        for col in out_cols:
            lines.append(f"        {col},")

        lines.append("        stg_pit.last_modified_on,")
        lines.append("        HASH(")
        hash_exprs = [col_expr(c) for c in out_cols]

        for idx, h in enumerate(hash_exprs):
            comma = "," if idx < len(hash_exprs) - 1 else ""
            lines.append(f"            {h}{comma}")
        lines.append("        )::BIGINT AS row_hash")
        lines.append("    FROM stg_pit")
        pk_main_join = " AND ".join([f"{main_alias}.{pk} = stg_pit.{pk}" for pk in pk_cols])
        lines.append(f"    LEFT JOIN {main_table} {main_alias}")
        lines.append(f"        ON {pk_main_join}")
        lines.append(f"        AND {main_alias}.{ts_col} = stg_pit.last_modified_on_1")
        for idx, j in enumerate(joins):
            lines.append(f"    LEFT JOIN {j['table']} {j['alias']}")
            lines.append(f"        ON {j['cond']}")
            lines.append(f"        AND {j['alias']}.{ts_col} = stg_pit.last_modified_on_{idx+2}")
        lines.append("),")
        lines.append("")

        pk_concat = " || ".join(pk_cols)
        lines.append("stg_delta_records AS (")
        lines.append("    SELECT *")
        lines.append("    FROM (")
        lines.append("        SELECT")
        lines.append("            CASE")
        lines.append(f"                WHEN LAG(row_hash) OVER (")
        lines.append(f"                    PARTITION BY {pk_concat}")
        lines.append(f"                    ORDER BY last_modified_on")
        lines.append(f"                ) = row_hash THEN 2")
        lines.append(f"                ELSE 1")
        lines.append(f"            END AS row_num,")
        lines.append(f"            *")
        lines.append(f"        FROM stg_pseudo_change")
        lines.append(f"        WHERE {pk_concat} IS NOT NULL")
        lines.append(f"        AND last_modified_on IS NOT NULL")
        lines.append("    )")
        lines.append("    WHERE row_num = 1")
        lines.append(")")
        lines.append("")
        lines.append("SELECT * EXCLUDE (row_num)")
        lines.append("FROM stg_delta_records")
        lines.append(f"ORDER BY {', '.join(pk_cols)}, last_modified_on")

        return "\n".join(lines)

    can_gen = all([target_db, target_schema, target_table, main_table, main_alias, pk_cols, ts_col, out_cols])

    pc1, pc2 = st.columns(2)
    if pc1.button("Preview SQL", disabled=not can_gen):
        st.code(build_scd_sql(), language="sql")

    if pc2.button("Generate SCD Table", type="primary", disabled=not can_gen):
        sql = build_scd_sql()
        st.code(sql, language="sql")
        with st.spinner("Creating SCD table..."):
            result = run_sql(sql)
            if result is not None:
                st.toast(f"SCD table {target_db}.{target_schema}.{target_table} created!", icon=":material/check_circle:")
                st.balloons()
                preview = run_sql(f"SELECT * FROM {target_db}.{target_schema}.{target_table} LIMIT 20")
                if preview is not None:
                    st.dataframe(preview, hide_index=True)
                cnt = run_sql(f"SELECT COUNT(*) AS cnt FROM {target_db}.{target_schema}.{target_table}")
                if cnt is not None:
                    st.metric("Total Records", cnt.iloc[0, 0])
            else:
                st.toast("Failed to create SCD table. Check errors above.", icon=":material/error:")
    # if pc2.button("Generate SCD Table", type="primary", disabled=not can_gen):
    #     sql = build_scd_sql()
    #     st.code(sql, language="sql")
    #     with st.spinner("Creating SCD table..."):
    #         result = run_sql(sql)
    #         if result is not None:
    #             st.success(f"SCD table {target_db}.{target_schema}.{target_table} created successfully!", icon=":material/check_circle:")
    #             st.toast("Table created!", icon=":material/check_circle:")
    #             query_str = f"SELECT * FROM {target_db}.{target_schema}.{target_table}"
    #             st.code(query_str, language="sql")
    #             st.caption("Copy the query above and open in a new worksheet to explore")
    #             preview = run_sql(f"SELECT * FROM {target_db}.{target_schema}.{target_table} LIMIT 20")
    #             if preview is not None:
    #                 st.dataframe(preview, hide_index=True)
    #             cnt = run_sql(f"SELECT COUNT(*) AS cnt FROM {target_db}.{target_schema}.{target_table}")
    #             if cnt is not None:
    #                 st.metric("Total Records", cnt.iloc[0, 0])
    #         else:
    #             st.error("Failed to create SCD table. Check errors above.", icon=":material/error:")

    if not can_gen:
        st.info("Fill in all required fields to enable generation")

    with st.expander("How PIT SCD Generation Works"):
        st.markdown("""
        **Point-in-Time (PIT) SCD Type 2 — matching the dbt macro pattern:**

        1. **Date CTEs** — Extract PKs + timestamps from each source table separately
        2. **Union** — Combine all PK+timestamp pairs to capture every point in time
        3. **PIT Table** — For each PK+timestamp, find the latest available record from each source via windowed MAX
        4. **Temporal Join** — Join back to source tables at their respective PIT timestamps to get column values
        5. **Hash** — HASH() of all output columns + metadata for change detection
        6. **Delta Filter** — LAG(hash) removes pseudo-changes (consecutive identical records)

        """)