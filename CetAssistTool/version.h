#ifndef VERSION_H
#define VERSION_H

/**
 测试使用
*/

/* 是否为正式版 */
#define IS_RELEASE_VERSION      ( 1 )

/* 图标 */
#define APP_NAME                "CetAssistTool"
#define PRODUCT_ICON            "images/favorite.ico"

/* 版本号定义 */
#define VER_MAJOR               1   /* 主版本号 */
#define VER_MINOR               1   /* 次版本号 */
#define VER_MICRO               2   /* 小版本号 */

/* 正式版发布日期 
 * (CXYQK5152.CAST110.<日期码>) 的含义：
    CXYQK5152: CetXiyuan QT Kernel 5.15.2
    CAST110: CetAssistTool 110
    日期码 = 年份字母 + 月份 + 日加月
      年份: A=2020, B=2021, C=2022, D=2023, E=2024, F=2025, G=2026, ... 逐年递增
      月份: 1~9 月用数字，10月=A, 11月=B, 12月=C
      日  : 编码值 = 日 + 月（如 22 = 16日 + 6月）
    当前值 F622 = F(2025) 6(6月) 22(22-6=16日) → 2025-06-16
    历史示例 EB17 = E(2024) B(11月) 17(17-11=6日) → 2024-11-06
*/
#define RELEASE_DATE            "(CXYQK5152.CAST110.F622)" // "(2025-06-16)"

/* 补丁包号(月+日+序号) */
#define PATCH_PACKET            "9201"

/* 版本宏定义 */
#define VERSION_CHECK(major, minor, micro)  ((major<<16)|(minor<<8)|(micro<<0))
#define VERSION_STRING(major, minor, micro) __STR(major) "." __STR(minor) "." __STR(micro)
#define DIRECT_STRING(major, minor, micro) __STR(major) __STR(minor) __STR(micro)
#define __STR(var)   #var

#if (IS_RELEASE_VERSION > 0)
#define TIP_VERSION             RELEASE_DATE
#define APP_VERSION             VERSION_STRING(VER_MAJOR, VER_MINOR, VER_MICRO)
#else
#define TIP_VERSION             RELEASE_DATE " Patch-" PATCH_PACKET
#define APP_VERSION             VERSION_STRING(VER_MAJOR, VER_MINOR, VER_MICRO) "." PATCH_PACKET
#endif

#define COMPANY_NAME            "CetXiyuan"

/* 文件版本 */
#define FILE_VERSION            VER_MAJOR,VER_MINOR,VER_MICRO
#define FILE_VERSION_STR        APP_VERSION

/* 产品版本 */
#define PRODUCT_VERSION         FILE_VERSION
#define PRODUCT_VERSION_STR     FILE_VERSION_STR

/* 文件描述 */
#define FILE_DESCRIPTION        APP_NAME " based on Qt 5.15.2 (MinGW, 32 bit)"

/* 版权 */
#define LEGAL_COPYRIGHT         "Copyright 2008-2035 The " COMPANY_NAME " Ltd. All rights reserved."

/* 原始应用名 */
#define ORIGINAL_NAME           APP_NAME ".exe"

/* 产品名称 */
#define PRODUCT_NAME            APP_NAME DIRECT_STRING(VER_MAJOR, VER_MINOR, 0)

/* 域名 */
#define ORGANIZATION_DOMAIN     "https://www.cetxiyuan.com/"

#endif // VERSION_H
