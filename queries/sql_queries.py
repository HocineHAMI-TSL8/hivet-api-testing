customer_query = """SELECT CUS_CID_CUST_ID AS customerID, CUS_NME_FULL_NAME AS fullName, 
                    CUS_NME_SHORT_NAME AS shortName, CUS_CDE_COUNTRY as country, CUS_CDE_CUST_STAT AS "status", 
                    CUS_CDE_CUST_DESC AS "classification", CUS_CDE_TRS_RPT_AR AS treasuryreportingareacode, 
                    CUS_CDE_DEPT AS department,  CUS_CDE_EXPENSE AS expensecode, CUS_IND_BROKER AS brokerindicator, 
                    CUS_IND_CRA AS craindicator, CUS_CDE_BRANCH AS branch, 
                    '' AS majorunderwriterindicator, CUS_CDE_PRIM_SIC AS primarysic,
                    CUS_CDE_SIC_CNTRY AS sicCountryCode, '' AS specialloanindicator, '' AS restrictedindicator
                    
                    FROM LIQ_TEST.LS2USER.TLS_CUSTOMER
                    
                    WHERE CUS_NME_FULL_NAME = ?"""

alias_query = """SELECT CAL_NME_ALIAS_NAME AS aliasValue, CAL_CDE_ALIAS_TYPE AS aliasType
                 
                 FROM LIQ_TEST.LS2USER.TLS_CUST_ALIAS
                 
                 
WHERE CAL_CID_CUST_ID = ?"""

mis_code_query = """SELECT MIC_CDE_MIS_TYPE AS "miscode_type", MIC_TXT_MIS_VALUE AS "valueFreeForm", 
                    '' AS valueCodeTable, '' AS deleteIndicator
                    
                    FROM LIQ_TEST.LS2USER.TLS_MIS_CODE

                    WHERE MIC_CID_CUST_ID = ?
       
                    """

profile_query = """SELECT prf.CPR_CDE_PRFL_TYPE as profileType, cust_loc.CLO_CDE_LOCATION as locationCode
                   
                   FROM LIQ_TEST.LS2USER.TLS_CUST_PROFILE AS prf 
                   
                   INNER JOIN LIQ_TEST.LS2USER.TLS_CUST_LOCATION AS cust_loc ON CPR_OID_PROFILE = CLO_RID_PROFILE 
                   
                   WHERE prf.CPR_CID_CUST_ID = ?"""

contact_query = """SELECT CON_NME_FIRST AS firstName, CON_NME_LAST AS lastName,
                   CON_IND_DEFAULT AS isdefault, CON_IND_FEE AS isforfees, CON_IND_INTEREST AS isforinterest,
                   CON_IND_LOAN AS isforloan, CON_IND_PRINCIPAL AS isforprincipal, CON_IND_SBLC AS isforsblc,
                   CON_CDE_PURPOSE AS purpose, CON_XID_EMAIL AS emailAddress, CON_CDE_LANGUAGE AS 'language',
                   CLO_CDE_LOCATION AS 'location', CLO_CDE_PRFL_TYPE AS profileType, '' AS contactRef, 
                   CON_RID_CONTACT AS contactId, CLO_RID_LOCATION AS locationId
                   FROM LIQ_TEST.LS2USER.TLS_CUST_CONTACT INNER JOIN LIQ_TEST.LS2USER.TLS_CUST_LOCATION ON 
                   CON_CID_CUST_ID = CLO_CID_CUST_ID
                   WHERE CON_CID_CUST_ID = ?"""

rmi_query = """SELECT CRI_RID_REM_INSTR as remittanceInstructionId, CRI_DSC_REM_INSTR AS "description", 
CRI_CDE_REM_METHOD AS paymentMethod,
               CRI_CDE_CURRENCY AS currency, CRI_IND_APPROVED AS approvalIndicator, CRI_IND_AUTO_DOIT AS autoDoIt,
               CRI_IND_DEFAULT AS isDefault,
               CRI_IND_FEES AS isApplicableForFees, CRI_IND_INTEREST AS isApplicableForInterest,
               CRI_IND_INCOMING AS isApplicableForIncomingTransfer,
               CRI_IND_LOAN AS isApplicableForLoan, CRI_IND_OUTGOING AS isApplicableForOutgoingTransfer,
               CRI_IND_PRINCIPAL AS isApplicableForPrincipal,
               CRI_IND_SBLC AS isApplicableForSblc, CRI_NME_DDA_ACCT AS ddaAccountName,
               CRI_XID_DDA_ACCT AS ddaAccountId, '' AS swiftMessageType, '' AS bankOperationCode, '' AS roleTypeCode, 
               CRI_XID_BENF_ACCT AS beneficiaryAccount, '' AS swiftBankID, '' AS useSendersCorrespondentForReceiver, 
               '' AS accountWithInstitution, '' AS rmiRef, CLO_CDE_PRFL_TYPE AS profileType, 
               CLO_CDE_LOCATION AS "location"
               FROM LIQ_TEST.LS2USER.TLS_CUST_REM_INSTR INNER JOIN LIQ_TEST.LS2USER.TLS_CUST_LOCATION ON 
               CRI_CID_CUST_ID = CLO_CID_CUST_ID  
               WHERE CRI_CID_CUST_ID = ?"""

address_query = """SELECT ADR_ADR_LINE_1 AS line1, ADR_ADR_LINE_2 AS line2, ADR_ADR_LINE_3 AS line3,
                   ADR_ADR_LINE_4 AS line4, ADR_ADR_CITY AS city, ADR_CDE_COUNTRY AS country,
                   ADR_CDE_PROVINCE AS province, ADR_ADR_ZIP_CODE AS zipCode, ADR_PHN_GENERAL AS phone,
                   ADR_CDE_STATE AS statecode, CLO_CDE_LOCATION AS "location"
                   FROM LIQ_TEST.LS2USER.TLS_CUST_ADDRESS INNER JOIN LIQ_TEST.LS2USER.TLS_CUST_LOCATION ON 
                   ADR_CID_CUST_ID = CLO_CID_CUST_ID
                   WHERE ADR_CID_CUST_ID = ?"""
# ===========================================================================================================================================================================================
customer_query_new = """
SELECT
    cus.CUS_CID_CUST_ID          AS "cusCidCustId",
    cus.CUS_NME_SHORT_NAME       AS "shortName",
    cus.CUS_NME_FULL_NAME        AS "fullName",
    cus.CUS_CDE_COUNTRY          AS "country",
    cus.CUS_XID_CUST_ID          AS "externalId",
    cus.CUS_CDE_BRANCH           AS "branch",
    cus.CUS_CDE_DEPT             AS "department",
    cus.CUS_CDE_CUST_STAT        AS "customerStatus",
    cus.CUS_CDE_CUST_DESC        AS "customerDescription",
    cus.CUS_CDE_EXPENSE          AS "expenseCode",
    cus.CUS_CDE_LEGAL            AS "legalCode",
    cus.CUS_CDE_PRIM_SIC         AS "primarySIC",
    cus.CUS_CDE_SIC_CNTRY        AS "sicCountryCode",
    cus.CUS_CDE_PROSPECT         AS "prospectCode",
    cus.CUS_CDE_TRS_RPT_AR       AS "treasuryReportingAreaCode",
    cus.CUS_CDE_LANGUAGE         AS "language",
    cus.CUS_CDE_MASTER_ACT       AS "masterAccountCode",
    cus.CUS_CDE_NTYP_PREF        AS "noticeTypePreference",
    cus.CUS_CID_IMM_PARENT       AS "immediateParent",
    imm.CUS_NME_SHORT_NAME       AS "immediateParentShortName",   -- joined display
    cus.CUS_CID_ULT_PARENT       AS "ultimateParent",
    ult.CUS_NME_SHORT_NAME       AS "ultimateParentShortName",    -- joined display
    cus.CUS_IND_CRA              AS "craIndicator",
    cus.CUS_IND_RESTRICT         AS "restrictedIndicator",
    cus.CUS_IND_SLG              AS "specialLoanIndicator",
    cus.CUS_IND_MAJ_UNDWRT       AS "majorUnderwriterIndicator",
    cus.CUS_IND_BROKER           AS "brokerIndicator",
    cus.CUS_IND_THRD_PTYON       AS "thirdPartyRecipientProfileOnlyIndicator",
    cus.CUS_IND_SIMPLIFIED       AS "simplifiedIndicator"
FROM
    LIQ_TEST.LS2USER.VLS_CUSTOMER cus
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUSTOMER imm ON cus.CUS_CID_IMM_PARENT = imm.CUS_CID_CUST_ID
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUSTOMER ult ON cus.CUS_CID_ULT_PARENT = ult.CUS_CID_CUST_ID
    WHERE cus.CUS_NME_FULL_NAME = ?
;"""


# -- =============================================================================
# -- 2. ALIAS
# --    Table : LIQ_TEST.LS2USER.VLS_CUST_ALIAS
# --    PK    : CAL_RID_CUST_ALIAS
# --    FK    : implicit join to LIQ_TEST.LS2USER.VLS_CUSTOMER on customer id (grouping key)
# -- =============================================================================
alias_query_new = """SELECT
    cal.CAL_RID_CUST_ALIAS       AS "calRidCustAlias",
    cal.CAL_CDE_ALIAS_TYPE       AS "aliasType",
    cal.CAL_NME_ALIAS_NAME       AS "aliasValue"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_ALIAS cal
WHERE cal.CAL_CID_CUST_ID = ?
;"""


# -- =============================================================================
# -- 3. MIS CODE
# --    Table : LIQ_TEST.LS2USER.VLS_MIS_CODE
# --    PK    : MIC_RID_MIS_CODE
# -- =============================================================================
mis_code_query_new = """SELECT
    mic.MIC_RID_MIS_CODE         AS "micRidMisCode",
    mic.MIC_CDE_MIS_TYPE         AS "type",
    mic.MIC_TXT_MIS_VALUE        AS "value",
    mic.MIC_CDE_MIS_VALUE        AS "valueType"
FROM
    LIQ_TEST.LS2USER.VLS_MIS_CODE mic
WHERE mic.MIC_CID_CUST_ID = ?
;"""


# -- =============================================================================
# -- 4. PERSONNEL
# --    Table : LIQ_TEST.LS2USER.VLS_CUST_PERSONNEL
# --    PK    : CPA_RID_CUST_PERS
# -- =============================================================================
personnel_query_new = """SELECT
    cpa.CPA_RID_CUST_PERS        AS "cpaRidCustPers",
    cpa.CPA_UID_USERID           AS "userId",
    cpa.CPA_IND_DEFAULT          AS "defaultIndicator",
    cpa.CPA_DTE_ASSIGNED         AS "dateAssigned",
    cpa.CPA_IND_ACCESS_MGR       AS "accessManagerIndicator"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_PERSONNEL cpa
WHERE cpa.CPA_CID_CUST_ID = ?
;"""


# -- =============================================================================
# -- 5. CONTACT
# --    Table  : LIQ_TEST.LS2USER.VLS_CUST_CONTACT
# --    PK     : CON_RID_CONTACT
# --    FK     : CON_RID_ADDRESS    → LIQ_TEST.LS2USER.VLS_CUST_ADDRESS (mailing address)
# --             CON_RID_EXPR_ADDR  → LIQ_TEST.LS2USER.VLS_CUST_ADDRESS (express address)
# --             CON_RID_PRIM_FAX   → LIQ_TEST.LS2USER.VLS_CUST_FAX     (primary fax)
# --             CON_RID_SCDY_FAX   → LIQ_TEST.LS2USER.VLS_CUST_FAX     (secondary fax)
# -- =============================================================================
contact_query_new = """SELECT
    con.CON_RID_CONTACT          AS "id",
    con.CON_NME_FIRST            AS "nameFirst",
    con.CON_NME_LAST             AS "nameLast",
    con.CON_NME_MIDDLE           AS "nameMiddle",
    con.CON_NME_PREFERRED        AS "namePreferred",
    con.CON_NME_PREFIX           AS "namePrefix",
    con.CON_NME_SALUTATION       AS "salutation",
    con.CON_CDE_LANGUAGE         AS "languageCode",
    con.CON_CDE_PURPOSE          AS "primaryPurposeCode",
    con.CON_TXT_DEPT             AS "department",
    con.CON_TXT_JOB_FUNC         AS "jobFunction",
    con.CON_PHN_PRIM_BSNS        AS "primaryPhone",
    con.CON_PHN_SCDY_BSNS        AS "secondaryPhone",
    con.CON_PHN_HOME_PHONE       AS "homePhone",
    con.CON_FAX_HOME             AS "homeFax",
    con.CON_IND_DEFAULT          AS "defaultIndicator",
    con.CON_IND_INACTIVE         AS "inactiveIndicator",
    con.CON_IND_LOAN             AS "loan",
    con.CON_IND_FEE              AS "fees",
    con.CON_IND_INTEREST         AS "interest",
    con.CON_IND_PRINCIPAL        AS "principal",
    con.CON_IND_SBLC             AS "sblc",
    con.CON_ADR_FLR_SUITE        AS "mailingAddressSuite",
    con.CON_ADR_EXPR_SUITE       AS "exprSuite",
    -- FK: mailing address
    con.CON_RID_ADDRESS          AS "mailingAddressId",
    mail_adr.ADR_DSC_ADDRESS     AS "mailingAddressCode",
    mail_adr.ADR_ADR_LINE_1      AS "mailingAddressLine1",
    mail_adr.ADR_ADR_CITY        AS "mailingAddressCity",
    mail_adr.ADR_CDE_COUNTRY     AS "mailingAddressCountry",
    -- FK: express address
    con.CON_RID_EXPR_ADDR        AS "exprAddressId",
    expr_adr.ADR_DSC_ADDRESS     AS "exprAddressCode",
    expr_adr.ADR_ADR_LINE_1      AS "exprAddressLine1",
    expr_adr.ADR_ADR_CITY        AS "exprAddressCity",
    -- FK: primary fax
    con.CON_RID_PRIM_FAX         AS "primaryFaxRef",
    prim_fax.FAX_FAX_NUMBER      AS "primaryFaxNumber",
    prim_fax.FAX_CDE_COUNTRY     AS "primaryFaxCountry",
    -- FK: secondary fax
    con.CON_RID_SCDY_FAX         AS "secondaryFaxRef",
    scdy_fax.FAX_FAX_NUMBER      AS "secondaryFaxNumber",
    scdy_fax.FAX_CDE_COUNTRY     AS "secondaryFaxCountry",
    -- direct fields
    con.CON_XID_EMAIL            AS "emailAddress",
    con.CON_TXT_TTL_CON          AS "title",
    con.CON_IND_CALL_BCK         AS "callbackIndicator"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_CONTACT con
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUST_ADDRESS mail_adr ON con.CON_RID_ADDRESS   = mail_adr.ADR_RID_ADDRESS
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUST_ADDRESS expr_adr ON con.CON_RID_EXPR_ADDR = expr_adr.ADR_RID_ADDRESS
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUST_FAX     prim_fax ON con.CON_RID_PRIM_FAX  = prim_fax.FAX_RID_FAX
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUST_FAX     scdy_fax ON con.CON_RID_SCDY_FAX  = scdy_fax.FAX_RID_FAX
WHERE con.CON_CID_CUST_ID = ?
;"""


# -- =============================================================================
# -- 6. LEGAL ADDRESS
# --    Table : LIQ_TEST.LS2USER.VLS_CUST_ADDRESS  (aliased LEGAL_)
# --    PK    : LEGAL_ADR_RID_ADDRESS  (= ADR_RID_ADDRESS with LEGAL_ prefix in mapping)
# --    Note  : The LEGAL_ prefix is a SQL-level alias applied in the master query;
# --            the physical column names are identical to the non-legal address block.
# -- =============================================================================
address_query_new = """SELECT
    adr.ADR_RID_ADDRESS          AS "adrRidAddress",
    adr.ADR_ADR_LINE_1           AS "addressLine1",
    adr.ADR_ADR_LINE_2           AS "addressLine2",
    adr.ADR_ADR_LINE_3           AS "addressLine3",
    adr.ADR_ADR_LINE_4           AS "addressLine4",
    adr.ADR_ADR_LINE_5           AS "addressLine5",
    adr.ADR_ADR_LINE_6           AS "addressLine6",
    adr.ADR_ADR_CITY             AS "city",
    adr.ADR_CDE_STATE            AS "stateCode",
    adr.ADR_CDE_PROVINCE         AS "province",
    adr.ADR_ADR_ZIP_CODE         AS "zipCode",
    adr.ADR_CDE_COUNTRY          AS "country",
    adr.ADR_PHN_GENERAL          AS "phone",
    cust.CUS_CDE_TRS_RPT_AR      AS "treasuryReportingAreaCode"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_ADDRESS adr
    JOIN LIQ_TEST.LS2USER.VLS_CUSTOMER cust ON adr.ADR_CID_CUST_ID  = cust.CUS_CID_CUST_ID
WHERE
    adr.ADR_CID_CUST_ID = ?
    AND adr.ADR_DSC_ADDRESS like '%LEGAL%'
;"""


# -- =============================================================================
# -- 7. PROFILE
# --    Table : LIQ_TEST.LS2USER.VLS_CUST_PROFILE
# --    PK    : CPR_RID_PROFILE
# --    Note  : CPR_CDE_PRFL_TYPE is the grouping key within a customer
# -- =============================================================================
profile_query_new = """SELECT
    cpr.CPR_RID_PROFILE              AS "cprRidProfile",
    cpr.CPR_CDE_PRFL_TYPE            AS "profileType",
    cpr.CPR_CDE_PAYEE_TYPE           AS "payeeType",
    cpr.CPR_CDE_TAX_EXEMP            AS "taxExemptCode",
    cpr.CPR_XID_TAXPAYER             AS "taxpayerId",
    cpr.CPR_CDE_PORT_ACT             AS "portfolioAction",
    cpr.CPR_DTE_CRED_REVW            AS "creditReviewDate",
    cpr.CPR_DTE_NXT_REVW             AS "portfolioNextReviewDate",
    cpr.CPR_CDE_UNFN_CCY             AS "unfundedRiskCurrency",
    cpr.CPR_AMT_UNFN_RISK            AS "unfundedRiskAmount",
    cpr.CPR_AMT_UNFN_USED            AS "unfundedRiskUsedAmount",
    cpr.CPR_NUM_RISK_FREQ            AS "unfundedRiskFrequency",
    cpr.CPR_DTE_RISK_EXP             AS "unfundedRiskExpDate",
    cpr.CPR_DTE_UNF_LST_AP           AS "unfundedRiskLastApprDate",
    cpr.CPR_IND_UNFN_RISK            AS "unfundedRiskIndicator",
    cpr.CPR_IND_WTCHFL_ACT           AS "watchfulAccountIndicator",
    cpr.CPR_IND_BRKFND_AGR           AS "breakfundingAgreementIndicator",
    cpr.CPR_IND_CREDITOR             AS "creditorIndicator",
    cpr.CPR_TXT_REF_ID               AS "sgrReferenceId"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_PROFILE cpr
WHERE cpr.CPR_CID_CUST_ID = ?
;"""

# -- =============================================================================
# -- 8. LOCATION
# --    Table : LIQ_TEST.LS2USER.VLS_CUST_LOCATION
# --    PK    : CLO_RID_LOCATION
# --    Note  : Natural key is CLO_CDE_LOCATION; CLO_IND_COMPLETE forced to N in Step 1
# -- =============================================================================
locations_query_new = """SELECT
    clo.CLO_RID_LOCATION             AS "cloRidLocation",
    clo.CLO_CDE_LOCATION             AS "locationCode",
    clo.CLO_IND_COMPLETE             AS "completedIndicator",
    clo.CLO_IND_QUAL_BUYER           AS "qualifiedBuyerIndicator",
    clo.CLO_CDE_LANGUAGE             AS "preferredLanguage",
    clo.CLO_CDE_TAX_EXEMP            AS "taxExemptCode",
    clo.CLO_XID_TAXPAYER             AS "taxpayerId",
    clo.CLO_IND_VAT_SUBJCT           AS "subjectToVATIndicator",
    clo.CLO_TXT_VAT_NUMBER           AS "vatNumber",
    clo.CLO_IND_AFFI_LEND            AS "affiliateLenderIndicator",
    clo.CLO_TXT_LEND_RSSD            AS "lenderRSSDId",
    clo.CLO_CDE_UNFN_CCY             AS "unfundedRiskCurrency",
    clo.CLO_AMT_UNFN_RISK            AS "unfundedRiskAmount",
    clo.CLO_AMT_UNFN_USED            AS "unfundedRiskUsedAmount",
    clo.CLO_NUM_RISK_FREQ            AS "unfundedRiskFrequency",
    clo.CLO_DTE_RISK_EXP             AS "unfundedRiskExpDate",
    clo.CLO_DTE_UNF_LST_AP           AS "unfundedRiskLastApprDate",
    clo.CLO_IND_UNFN_RISK            AS "unfundedRiskIndicator",
    clo.CLO_IND_WTCHFL_ACT           AS "watchfulAccountIndicator",
    clo.CLO_IND_BRKFND_AGR           AS "breakfundingAgreementIndicator",
    clo.CLO_TXT_DTCC_MEI             AS "meiNumber",
    clo.CLO_IND_FPML_ENB             AS "fpmlEnabledIndicator",
    clo.CLO_RID_PROFILE              AS "profileId"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_LOCATION clo
WHERE CLO_CID_CUST_ID = ?
;"""


# -- =============================================================================
# -- 9. ADDRESS (non-legal)
# --    Table : LIQ_TEST.LS2USER.VLS_CUST_ADDRESS
# --    PK    : ADR_RID_ADDRESS
# --    Note  : Referenced by LIQ_TEST.LS2USER.VLS_CUST_CONTACT (mailing + express) and LIQ_TEST.LS2USER.VLS_CUST_LOCATION
# -- =============================================================================
address_query2_new = """SELECT
    adr.ADR_CID_CUST_ID          AS "customerId",
    loc.CLO_CDE_LOCATION         AS "locationId",

    adr.ADR_RID_ADDRESS          AS "adrRidAddress",
    adr.ADR_DSC_ADDRESS          AS "addressCode",
    adr.ADR_CDE_ADR_TYPE         AS "adrCdeAdrType",
    adr.ADR_ADR_LINE_1           AS "addressLine1",
    adr.ADR_ADR_LINE_2           AS "addressLine2",
    adr.ADR_ADR_LINE_3           AS "addressLine3",
    adr.ADR_ADR_LINE_4           AS "addressLine4",
    adr.ADR_ADR_LINE_5           AS "addressLine5",
    adr.ADR_ADR_LINE_6           AS "addressLine6",
    adr.ADR_ADR_CITY             AS "city",
    adr.ADR_CDE_STATE            AS "stateCode",
    adr.ADR_CDE_PROVINCE         AS "province",
    adr.ADR_ADR_ZIP_CODE         AS "zipCode",
    adr.ADR_CDE_COUNTRY          AS "country",
    adr.ADR_PHN_GENERAL          AS "phone",
    cust.CUS_CDE_TRS_RPT_AR      AS "treasuryReportingAreaCode"

FROM LIQ_TEST.LS2USER.VLS_CUST_ADDRESS adr

JOIN LIQ_TEST.LS2USER.TLS_CUST_LOCATION loc
    ON adr.ADR_CID_CUST_ID = loc.CLO_CID_CUST_ID
   AND adr.ADR_CDE_LOCATION = loc.CLO_CDE_LOCATION
JOIN LIQ_TEST.LS2USER.VLS_CUSTOMER AS cust ON adr.ADR_CID_CUST_ID  = cust.CUS_CID_CUST_ID 
WHERE loc.CLO_CID_CUST_ID = ?;
;"""


# -- =============================================================================
# -- 10. FAX
# --     Table : LIQ_TEST.LS2USER.VLS_CUST_FAX
# --     PK    : FAX_RID_FAX
# --     Note  : Referenced by LIQ_TEST.LS2USER.VLS_CUST_CONTACT (CON_RID_PRIM_FAX / CON_RID_SCDY_FAX)
# -- =============================================================================
fax_query_new = """SELECT
    fax.FAX_RID_FAX              AS "faxRidFax",
    fax.FAX_CDE_COUNTRY          AS "countryCode",
    fax.FAX_DSC_FAX              AS "faxDescription",
    fax.FAX_FAX_NUMBER           AS "faxNumber"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_FAX fax
;"""


# -- =============================================================================
# -- 11. SERVICING GROUP
# --     Table : LIQ_TEST.LS2USER.VLS_CUST_FAX_RC_GR
# --     PK    : FRG_RID_FAX_GROUP
# --     FK    : FRG_RID_PRIM_CONT → LIQ_TEST.LS2USER.VLS_CUST_CONTACT (primary contact)
# -- =============================================================================
sg_query_new = """SELECT DISTINCT
    frg.FRG_RID_LOCATION         AS "locationId",
    frg.FRG_RID_FAX_GROUP        AS "frgRidFaxGroup",
    frg.FRG_NME_ALIAS            AS "alias",
    frg.FRG_NME_FAX_GROUP        AS "groupName",
    frg.FRG_IND_STANDARD         AS "standardIndicator",
    frg.FRG_IND_ACTIVE           AS "activeIndicator",
    frg.FRG_RID_PRIM_CONT        AS "primaryContactRID",
    prim_con.CON_NME_FIRST       AS "primaryContactFirstName",
    prim_con.CON_NME_LAST        AS "primaryContactLastName"
FROM
    LIQ_TEST.LS2USER.VLS_CUSTOMER          cus
    JOIN LIQ_TEST.LS2USER.VLS_CUST_CONTACT con
        ON con.CON_CID_CUST_ID = cus.CUS_CID_CUST_ID  
    JOIN LIQ_TEST.LS2USER.VLS_CUST_FRG_CONT cfc
        ON cfc.CFC_RID_CONTACT = con.CON_RID_CONTACT
    JOIN LIQ_TEST.LS2USER.VLS_CUST_FAX_RC_GR frg
        ON frg.FRG_RID_FAX_GROUP = cfc.CFC_RID_FAX_GROUP
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUST_CONTACT prim_con
        ON prim_con.CON_RID_CONTACT = frg.FRG_RID_PRIM_CONT
WHERE
    cus.CUS_CID_CUST_ID = ?
;"""


# -- =============================================================================
# -- 12. SG CONTACT ASSOCIATION
# --     Table : LIQ_TEST.LS2USER.VLS_CUST_FRG_CONT
# --     PK    : CFC_RID_CONTACT (composite dedup key with parent SG)
# --     FK    : CFC_RID_CONTACT → LIQ_TEST.LS2USER.VLS_CUST_CONTACT
# -- =============================================================================
sg_assoc_query_new = """SELECT
    cfc.CFC_RID_FAX_GROUP        AS "sgId",
    cfc.CFC_RID_CONTACT          AS "contactRef",
    con.CON_NME_FIRST            AS "contactFirstName",
    con.CON_NME_LAST             AS "contactLastName"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_FRG_CONT cfc
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUST_CONTACT con ON cfc.CFC_RID_CONTACT = con.CON_RID_CONTACT
WHERE con.CON_CID_CUST_ID = ?
;"""


# -- =============================================================================
# -- 13. SG REMITTANCE INSTRUCTION ASSOCIATION
# --     Table : LIQ_TEST.LS2USER.VLS_SGR_REM_INSTR
# --     PK    : SCR_RID_REM_INSTR (dedup key)
# --     FK    : SCR_RID_REM_INSTR → LIQ_TEST.LS2USER.VLS_CUST_REM_INSTR
# -- =============================================================================
sg_rmi_query_new = """SELECT
    scr.SCR_RID_CUS_SVC_GR       AS "sgId",
    scr.SCR_RID_REM_INSTR        AS "remittanceInstructionId",
    scr.SCR_IND_STD_INS          AS "markRIStandardIndicator",
    cri.CRI_DSC_REM_INSTR        AS "remittanceDescription", 
    cri.CRI_CDE_CURRENCY         AS "remittanceCurrency"
FROM
    LIQ_TEST.LS2USER.VLS_SGR_REM_INSTR scr
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUST_REM_INSTR cri 
        ON scr.SCR_RID_REM_INSTR = cri.CRI_RID_REM_INSTR
WHERE
    cri.CRI_CID_CUST_ID = ?
;"""


# -- =============================================================================
# -- 14. EXTERNAL RATING
# --     Table : LIQ_TEST.LS2USER.VLS_CUST_RATING
# --     PK    : CRA_RID_CUST_RTG
# -- =============================================================================
ext_rating_query_new = """SELECT
    cra.CRA_RID_CUST_RTG         AS "craRidCustRtg",
    cra.CRA_CDE_EXTRTG_TYP       AS "ratingType",
    cra.CRA_CDE_RTG_CURR         AS "rating",
    cra.CRA_DTE_RATING_EFF       AS "startDate"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_RATING cra
;"""


# -- =============================================================================
# -- 15. INTERNAL RATING
# --     Table : LIQ_TEST.LS2USER.VLS_INTERNAL_RTG
# --     PK    : IRT_RID_INTRL_RTG
# -- =============================================================================
int_rating_query_new = """SELECT
    irt.IRT_RID_INTRL_RTG        AS "irtRidIntrlRtg",
    irt.IRT_CDE_INTRTG_TYP       AS "ratingType",
    irt.IRT_CDE_INTRL_RTG        AS "ratingCode",
    irt.IRT_TXT_INTRL_RTG        AS "ratingValue",
    irt.IRT_DTE_RATING_EFF       AS "effectiveDate",
    irt.IRT_DTE_RATING_EXP       AS "expiryDate",
    irt.IRT_PCT_INTRL_RTG        AS "percentage"
FROM
    LIQ_TEST.LS2USER.VLS_INTERNAL_RTG irt
;"""


# -- =============================================================================
# -- 16. CUSTOMER COUNTRY
# --     Table : LIQ_TEST.LS2USER.VLS_CUST_COUNTRY
# --     PK    : CCO_RID_CUST_CTRY
# --     FK    : CCO_RID_IM_PAR_CTY → LIQ_TEST.LS2USER.VLS_CUST_COUNTRY (self-ref, immediate parent country)
# -- =============================================================================
cust_cntry_query_new = """SELECT
    cco.CCO_RID_CUST_CTRY        AS "ccoRidCustCtry",
    cco.CCO_CDE_COUNTRY          AS "countryCode",
    cco.CCO_NME_CUST_CTRY        AS "fullname",
    cco.CCO_RID_IM_PAR_CTY       AS "immediateParent",
    par.CCO_NME_CUST_CTRY        AS "immediateParentCountryName",  -- resolved display
    cco.CCO_CDE_PRIM_SIC         AS "primarySIC",
    cco.CCO_XID_MCN              AS "masterCustNumber",
    cco.CCO_CDE_INTRN_RSK2       AS "countryRiskCode",
    cco.CCO_DTE_INTRN_RSK2       AS "countryRiskEffectiveDate"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_COUNTRY cco
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUST_COUNTRY par ON cco.CCO_RID_IM_PAR_CTY = par.CCO_RID_CUST_CTRY
;"""


# -- =============================================================================
# -- 17. SECONDARY SIC
# --     Table : LIQ_TEST.ZLS2USER.VLS_CUST_SEC_SIC
# --     PK    : composite (CSS_CDE_SIC, CSS_CDE_SIC_CNTRY)
# -- =============================================================================
sic_query_new = """SELECT
    css.CSS_CDE_SIC              AS "sicCode",
    css.CSS_CDE_SIC_CNTRY        AS "sicCountryCode"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_SEC_SIC css
;"""


# -- =============================================================================
# -- 18. CONTACT-LOCATION LINK
# --     Table : LIQ_TEST.LS2USER.VLS_CUST_CONT_LOC
# --     PK    : composite (CCL_RID_CONTACT, CCL_RID_LOCATION)
# --     FK    : CCL_RID_CONTACT  → LIQ_TEST.LS2USER.VLS_CUST_CONTACT
# --             CCL_RID_LOCATION → LIQ_TEST.LS2USER.VLS_CUST_LOCATION
# -- =============================================================================
contact_location_query_new = """SELECT
    ccl.CCL_RID_CONTACT          AS "contactRef",
    ccl.CCL_RID_LOCATION         AS "locationId",
    con.CON_NME_FIRST            AS "contactFirstName",
    con.CON_NME_LAST             AS "contactLastName",
    clo.CLO_CDE_LOCATION         AS "locationCode"
FROM
    LIQ_TEST.LS2USER.VLS_CUST_CONT_LOC ccl
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUST_CONTACT  con ON ccl.CCL_RID_CONTACT  = con.CON_RID_CONTACT
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUST_LOCATION clo ON ccl.CCL_RID_LOCATION = clo.CLO_RID_LOCATION

WHERE clo.CLO_CID_CUST_ID = ?
;"""


# -- =============================================================================
# -- 19. RMI ROOT
# --     Table : LIQ_TEST.LS2USER.VLS_CUST_REM_INSTR
# --     PK    : CRI_RID_REM_INSTR
# --     Note  : CRI_CID_CUST_ID is the grouping key (FK to LIQ_TEST.LS2USER.VLS_CUSTOMER)
# --             CRI_IND_APPROVED forced to N on ingestion
# -- =============================================================================
rmi_root_query_new = """
SELECT
    cri.CRI_RID_REM_INSTR        AS "id",
    cri.CRI_CID_CUST_ID          AS "cusCidCustId",
    lri.LRI_RID_LOCATION         AS "locationId",
    cri.CRI_DSC_REM_INSTR        AS "description",
    cri.CRI_CDE_CURRENCY         AS "currency",
    cri.CRI_CDE_REM_METHOD       AS "remittanceMethod",
    cri.CRI_IND_APPROVED         AS "approvalIndicator",
    cri.CRI_IND_AUTO_DOIT        AS "autoDoIt",
    cri.CRI_IND_DEFAULT          AS "default",
    cri.CRI_IND_FEES             AS "feesIndicator",
    cri.CRI_IND_INCOMING         AS "incomingTransferIndicator",
    cri.CRI_IND_INTEREST         AS "interestIndicator",
    cri.CRI_IND_LOAN             AS "loanProductIndicator",
    cri.CRI_IND_OUTGOING         AS "outgoingTransferIndicator",
    cri.CRI_IND_PRINCIPAL        AS "principalIndicator",
    cri.CRI_IND_SBLC             AS "sblcProductIndicator",
    cri.CRI_IND_SIMPLIFIED       AS "simplifiedInstructionIndicator",
    cri.CRI_XID_BENF_ACCT        AS "beneficiaryAccount",
    cri.CRI_NME_DDA_ACCT         AS "ddaAccountName",
    cri.CRI_XID_DDA_ACCT         AS "ddaAccountId",
    CAST(cri.CRI_AMT_IMT_THRSHL AS VARCHAR(50)) AS "imtThreshold",
    cri.CRI_CDE_ABA_NUM          AS "abaNumber",
    cri.CRI_CDE_BENF_TYPE        AS "beneficiaryType",
    cri.CRI_CDE_CHIPS_NUM        AS "chipsNumber",
    cri.CRI_CDE_DIVISION         AS "division",
    cri.CRI_CDE_NOSTRO_NTF       AS "nostroPaymentNotificationType",
    cri.CRI_TXT_IMT_FAX          AS "imtFaxText",
    cri.CRI_TXT_TLX_ANS_BK       AS "telexAnswerBack",
    cri.CRI_TXT_TLX_DL_DGS       AS "telexDialDigits",
    cri.CRI_UID_APPRV_USER       AS "approvingUser",
    cri.CRI_XID_BOOK_AC_NO       AS "bookTransferAccountNumber",
    cri.CRI_XID_CHIPS_UID        AS "chipsUID",
    cri.CRI_XID_SWIFT_BIC        AS "swiftBankIdentificationCode",
    cri.CRI_CDE_OBJ_STATE        AS "statusCode"
FROM LIQ_TEST.LS2USER.VLS_CUST_REM_INSTR cri
LEFT JOIN LIQ_TEST.LS2USER.VLS_LOC_REM_INSTR lri
    ON lri.LRI_RID_REM_INSTR = cri.CRI_RID_REM_INSTR
WHERE cri.CRI_CID_CUST_ID = ?
;"""


# -- =============================================================================
# -- 20. RMI MESSAGE
# --     Table : LIQ_TEST.LS2USER.VLS_REM_INSTR_MSG
# --     PK    : IRI_RID_IMT_RI_MSG
# --     Note  : child of LIQ_TEST.LS2USER.VLS_CUST_REM_INSTR (join via parent RMI RID)
# -- =============================================================================
rmi_message_query_new = """SELECT
    iri.IRI_RID_REM_INSTR        AS "rmiId",
    iri.IRI_RID_IMT_RI_MSG       AS "id",
    iri.IRI_CDE_MSG_TYPE         AS "swiftMessageType",
    iri.IRI_CDE_BNK_OP           AS "bankOperationCode",
    iri.IRI_CDE_INST_CODE        AS "instructionCode",
    iri.IRI_CDE_DTLS_CHGES       AS "detailsOfChargesCode",
    iri.IRI_IND_USE_SRCOR        AS "useSendersCorrespondentForReceiver",
    iri.IRI_DSC_NARRATIVE        AS "narrative",
    iri.IRI_TXT_ADD_INFO         AS "otherInstructions",
    iri.IRI_TXT_SDR_RVR_TX       AS "senderToReceiverInformation",
    iri.IRI_TXT_PAYMT_DTLS       AS "detailsOfPayment",
    iri.IRI_TXT_REG_REF          AS "registrationReference",*
FROM
    LIQ_TEST.LS2USER.VLS_REM_INSTR_MSG iri
WHERE iri.IRI_RID_REM_INSTR = 'fd7gpu37xeaqo8j555000000'
;"""

# -- =============================================================================
# -- 21. RMI SWIFT ROLE
# --     Tables: LIQ_TEST.LS2USER.VLS_IMT_ROLE  (IMR_*)
# --             LIQ_TEST.LS2USER.VLS_SWIFT_BIC (SWF_*)  — joined via IMR_RID_SWFT_ID
# --     PK    : IMR_RID_SWFT_ROLE
# --     FK    : IMR_RID_SWFT_ID → LIQ_TEST.LS2USER.VLS_SWIFT_BIC
# --     Note  : IMR_CDE_SWFT_RTYP = 'ORCSR' is excluded from payload
# -- =============================================================================
swift_role_query_new = """SELECT
    imr.IMR_RID_SWFT_ROLE        AS "id",
    imr.IMR_RID_REM_INSTR        AS "messageId",          -- parent RMI link
    imr.IMR_CDE_SWFT_RTYP        AS "roleTypeCode",
    imr.IMR_RID_SWFT_ID          AS "swiftBicInternalId",
    swf.SWF_CDE_SWIFT_BIC        AS "swiftId",
    swf.SWF_NME_FULL             AS "swiftBicFullName",
    imr.IMR_TXT_ACCT_NO          AS "accountNumber",
    imr.IMR_TXT_DESC             AS "description",
    imr.IMR_TXT_ANSWRBACK        AS "answerBack",
    imr.IMR_TXT_TELEX_NO         AS "telexNumber",
    imr.IMR_TXT_CLG_CODE         AS "localClearingCode",
    imr.IMR_CDE_LOCCL_TYPE       AS "localClearingType"
FROM
    LIQ_TEST.LS2USER.VLS_IMT_ROLE imr
    LEFT JOIN LIQ_TEST.LS2USER.VLS_SWIFT_BIC swf ON imr.IMR_RID_SWFT_ID = swf.SWF_RID_SWIFT_BANK
WHERE IMR_RID_REM_INSTR='fd7gpu37xeaqo8j55b000000'
;"""


# -- =============================================================================
# -- 22. RMI LOCATION LINK
# --     Table : LIQ_TEST.LS2USER.VLS_LOC_REM_INSTR
# --     PK    : LRI_RID_LOC_RI
# --     FK    : LRI_RID_LOCATION → LIQ_TEST.LS2USER.VLS_CUST_LOCATION
# -- =============================================================================
rmi_location_query_new = """SELECT
    lri.LRI_RID_LOC_RI           AS "rmiLocRid",
    lri.LRI_RID_LOCATION         AS "locationId",
    clo.CLO_CDE_LOCATION         AS "locationCode",
    clo.CLO_IND_COMPLETE         AS "completedIndicator",
    lri.LRI_RID_REM_INSTR        AS "rmiRef"
FROM
    LIQ_TEST.LS2USER.VLS_LOC_REM_INSTR lri
    LEFT JOIN LIQ_TEST.LS2USER.VLS_CUST_LOCATION clo ON lri.LRI_RID_LOCATION = clo.CLO_RID_LOCATION
WHERE 
clo.CLO_CID_CUST_ID=?
;"""
