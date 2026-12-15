#!/usr/bin/env python3
"""
Generates the ex3 semantic-analyzer test suite into tests/cases and tests/expected.

Every expected result is derived from the ex3 / ex2 / ex1 specs, never from the
implementation. Hand-written programs mark the line of the expected error with a
trailing "@E" (stripped before writing). A program with no marker is expected to
print OK. Lexical tests pass their expected output ("ERROR") explicitly.

Usage:  python3 tests/gen_tests.py   then   python3 tests/run_tests.py
"""
import pathlib
import re
import shutil
import textwrap

ROOT = pathlib.Path(__file__).resolve().parent
CASES = ROOT / "cases"
EXPECTED = ROOT / "expected"

TESTS = []
MARK = re.compile(r"[ \t]*@E[ \t]*$")


def T(cat, name, src, expected=None, crlf=False):
    src = textwrap.dedent(src).strip("\n") + "\n"
    lines = src.split("\n")
    err_line = None
    for i, line in enumerate(lines):
        if MARK.search(line):
            if err_line is None:
                err_line = i + 1
            lines[i] = MARK.sub("", line)
    src = "\n".join(lines)
    if expected is None:
        expected = "OK" if err_line is None else "ERROR(%d)" % err_line
    if crlf:
        src = src.replace("\n", "\r\n")
    TESTS.append((cat, name, src, expected))


# =============================================================================
# 1. Every example from the ex3 spec tables
# =============================================================================
def spec_tables():
    c = "01_spec_tables"
    T(c, "t1_1_extends_class_defined_later", """
        class Son extends Father @E
        {
            int bar;
        }
        class Father
        {
            void foo() { PrintInt(8); }
        }
    """)
    T(c, "t1_2_field_of_class_defined_later", """
        class Edge
        {
            Vertex u; @E
            Vertex v;
        }
        class Vertex
        {
            int weight;
        }
    """)
    T(c, "t1_3_method_called_before_defined", """
        class UseBeforeDef
        {
            void foo() { bar(8); } @E
            void bar(int i) { PrintInt(i); }
        }
    """)
    T(c, "t1_4_field_used_before_defined", """
        class UseBeforeDef
        {
            void foo() { PrintInt(i); } @E
            int i;
        }
    """)
    T(c, "t2_1_override_different_return", """
        class Father
        {
            int foo() { return 8; }
        }
        class Son extends Father
        {
            void foo() { PrintInt(8); } @E
        }
    """)
    T(c, "t2_2_override_same_signature", """
        class Father
        {
            int foo(int i) { return 8; }
        }
        class Son extends Father
        {
            int foo(int j) { return j; }
        }
    """)
    T(c, "t2_3_overload_same_class", """
        class IllegalSameName
        {
            void foo() { PrintInt(8); }
            void foo(int i) { PrintInt(i); } @E
        }
    """)
    T(c, "t2_4_override_param_subclass", """
        class Father
        {
            int foo(Father f) { return 8; }
        }
        class Son extends Father
        {
            int foo(Son s) { return 8; } @E
        }
    """)
    T(c, "t2_5_method_same_name_as_field", """
        class IllegalSameName
        {
            int foo;
            void foo(int i) { PrintInt(i); } @E
        }
    """)
    T(c, "t2_6_field_shadows_father_field", """
        class Father
        {
            int foo;
        }
        class Son extends Father
        {
            string foo; @E
        }
    """)
    T(c, "t2_7_method_shadows_father_field", """
        class Father
        {
            int foo;
        }
        class Son extends Father
        {
            void foo() { return; } @E
        }
    """)
    T(c, "t3_son_passed_as_father", """
        class Father { int i; }
        class Son extends Father { int j; }
        void foo(Father f) { PrintInt(f.i); }
        void main(){ Son s; foo(s); }
    """)
    T(c, "t4_nil_passed_as_class", """
        class Father { int i; }
        void foo(Father f){ PrintInt(f.i); }
        void main(){ foo(nil); }
    """)
    T(c, "t5_array_types_not_interchangeable", """
        array gradesArray = int[];
        array IDsArray = int[];
        void F(IDsArray ids){ PrintInt(ids[6]); }
        void main()
        {
            IDsArray ids := new int[8];
            gradesArray grades := new int[8];
            F(grades); @E
        }
    """)
    T(c, "t6_nil_passed_as_array", """
        array IntArray = int[];
        void F(IntArray A){ PrintInt(A[8]); }
        void main(){ F(nil); }
    """)
    T(c, "t7_1_class_var_nil", """
        class Father { int i; }
        Father f := nil;
    """)
    T(c, "t7_2_father_var_new_son", """
        class Father { int i; }
        class Son extends Father { int j; }
        Father f := new Son;
    """)
    T(c, "t7_3_assign_distinct_array_types", """
        array gradesArray = int[];
        array IDsArray = int[];
        IDsArray i := new int[8];
        gradesArray g := new int[8];
        void foo() { i := g; } @E
    """)
    T(c, "t7_4_string_nil", """
        string s := nil; @E
    """)
    T(c, "t8_1_class_eq_nil", """
        class Father { int i; int j; }
        int Check(Father f)
        {
            if (f = nil)
            {
                return 800;
            }
            return 774;
        }
    """)
    T(c, "t8_2_string_eq_literal", """
        int Check(string s)
        {
            return s = "abc";
        }
    """)
    T(c, "t8_3_eq_distinct_array_types", """
        array gradesArray = int[];
        array IDsArray = int[];
        IDsArray i:= new int[8];
        gradesArray g:=new int[8];
        int j := i = g; @E
    """)
    T(c, "t8_4_string_eq_string_global", """
        string s1;
        string s2 := "abc";
        int i := s1 = s2;
    """)
    T(c, "t9_1_divide_by_constant_zero", """
        class Father
        {
            int foo() { return 8/0; } @E
        }
    """)
    T(c, "t9_2_string_concat_fields", """
        class Father { string s1; string s2; }
        void foo(Father f)
        {
            f.s1 := f.s1 + f.s2;
        }
    """)
    T(c, "t9_3_string_less_than", """
        class Father { string s1; string s2; }
        void foo(Father f)
        {
            int i := f.s1 < f.s2; @E
        }
    """)
    T(c, "t9_4_int_less_than_field", """
        class Father { int j; int k; }
        int foo(Father f)
        {
            int i := 620;
            return i < f.j;
        }
    """)
    T(c, "t10_1_local_shadows_global", """
        int salary := 7800;
        void foo()
        {
            string salary := "six";
        }
    """)
    T(c, "t10_2_param_shadows_global", """
        int salary := 7800;
        void foo(string salary)
        {
            PrintString(salary);
        }
    """)
    T(c, "t10_3_local_redeclares_param", """
        void foo(string salary)
        {
            int salary := 7800; @E
            PrintString(salary);
        }
    """)
    T(c, "t10_4_field_and_local_shadow_global", """
        string myvar := "ab";
        class Father
        {
            Father myvar := nil;
            void foo()
            {
                int myvar := 100;
                PrintInt(myvar);
            }
        }
    """)
    T(c, "t10_5_method_shadows_global_function", """
        int foo(string s) { return 800;}
        class Father
        {
            string foo(string s)
            {
                return s;
            }
            void Print()
            {
                PrintString(foo("Jerry"));
            }
        }
    """)


# =============================================================================
# 2. Lexical errors (output is plain ERROR, no line number)
# =============================================================================
def lexical():
    c = "02_lexical"

    def lex(name, line, expected="ERROR"):
        T(c, name, """
            void main()
            {
                int x := 1;
                string s := "a";
                %s
            }
        """ % line, expected)

    lex("leading_zero_007", "x := 007;")
    lex("leading_zero_00", "x := 00;")
    lex("leading_zero_01", "x := 01;")
    lex("leading_zero_negative", "x := -05;")
    lex("int_overflow_32768", "x := 32768;")
    lex("int_overflow_99999", "x := 99999;")
    lex("int_overflow_six_digits", "x := 100000;")
    lex("int_overflow_negative_32768", "x := -32768;")
    lex("int_overflow_huge", "x := 99999999999999999999;")
    lex("string_with_digit", 's := "abc1";')
    lex("string_with_space", 's := "a b";')
    lex("string_with_underscore", 's := "a_b";')
    lex("string_with_bang", 's := "hi!";')
    lex("string_with_backslash", 's := "a\\nb";')
    lex("string_unclosed", 's := "abc;')
    lex("string_single_quotes", "s := 'a';")
    lex("id_with_underscore", "int my_var := 1;")
    lex("id_starting_with_underscore", "int _x := 1;")
    lex("char_hash", "x := 1 # 2;")
    lex("char_at", "x := @;")
    lex("char_dollar", "int $x := 1;")
    lex("char_ampersand", "x := 1 & 2;")
    lex("char_pipe", "x := 1 | 2;")
    lex("char_bang_in_code", "x := !1;")
    lex("char_question_in_code", "x := 1 ? 2;")
    lex("char_colon_alone", "x : 1;")
    lex("char_percent", "x := 5 % 2;")
    lex("char_tilde", "x := ~1;")
    lex("char_caret", "x := 1 ^ 2;")
    lex("char_backtick", "x := `1;")
    lex("line_comment_comma", "// a, b")
    lex("line_comment_colon", "// note: x")
    lex("line_comment_equals", "// x = 1")
    lex("line_comment_double_quote", '// say "hi"')
    lex("line_comment_less_than", "// a < b")
    lex("line_comment_greater_than", "// a > b")
    lex("line_comment_underscore", "// a_b")
    lex("line_comment_assign", "// x := 1")
    lex("block_comment_comma", "/* a, b */")
    lex("block_comment_assign", "/* x := 1 */")
    lex("block_comment_quote", '/* "q" */')
    lex("block_comment_hash", "/* #include */")
    lex("block_comment_multiline_bad_char", "/* line one\n            line two, bad */")
    lex("block_comment_unclosed_star", "/* abc *")
    # valid lexical edge cases
    lex("comment_all_allowed_chars", "// abc XYZ 0123456789 ( ) [ ] { } ? ! + - * / . ;", "OK")
    lex("block_comment_all_allowed_chars",
        "/* abc XYZ 0123456789 ( ) [ ] { } ? ! + - * / . ;\n            more lines\n            */", "OK")
    lex("block_comment_empty", "/**/", "OK")
    lex("block_comment_three_stars", "/***/", "OK")
    lex("block_comment_stars_and_slashes", "/* ** // / * */", "OK")
    lex("block_comment_nested_opener", "/* /* */", "OK")
    lex("line_comment_inside_block", "/* // */ x := 2;", "OK")
    lex("block_comment_between_tokens", "x /* c */ := /* d */ 2;", "OK")
    lex("max_int_32767", "x := 32767;", "OK")
    lex("min_int_minus_32767", "x := -32767;", "OK")
    lex("zero", "x := 0;", "OK")
    lex("minus_zero", "x := -0;", "OK")
    lex("empty_string", 's := "";', "OK")
    lex("long_string", 's := "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";', "OK")
    lex("ids_with_keyword_prefixes",
        "int android := 1; int order := 2; int iff := 3; int classes := 4; int newx := 5; "
        "int nilly := 6; int returned := 7; int voidy := 8; int arrays := 9; int extendsx := 10; "
        "int whiles := 11; int elsewhere := 12; int strings := 13; int ints := 14;", "OK")
    lex("keywords_are_case_sensitive", "int If := 1; int CLASS := 2; int Nil := 3; int WHILE := If + CLASS + Nil;", "OK")
    lex("ids_with_digits", "int a1b2c3 := 1; int Z9 := a1b2c3;", "OK")
    lex("no_spaces_needed", "x:=1+2*3-4/2;s:=s+\"b\";", "OK")
    lex("tabs_as_whitespace", "x\t:=\t1\t+\t2;", "OK")

    T(c, "lexical_error_beats_earlier_semantic_error", """
        void main()
        {
            undefinedVar := 5;
            int x := 1;
            int y := 2;
            x := 007;
        }
    """, "ERROR")
    T(c, "lexical_error_beats_earlier_type_error", """
        void main()
        {
            string s := 5;
            int x := 1;
        }
        int y := 1 # 2;
    """, "ERROR")
    T(c, "lexical_error_last_char_of_file", """
        void main()
        {
            PrintInt(1);
        }
        $
    """, "ERROR")
    T(c, "lexical_error_inside_class", """
        class A
        {
            int x := 1;
            string s := "bad1";
        }
    """, "ERROR")
    T(c, "unclosed_block_comment_swallows_rest", """
        void main()
        {
            PrintInt(1);
        }
        /* never closed
        void f() { PrintInt(2); }
    """, "ERROR")
    T(c, "crlf_line_endings_valid", """
        void main()
        {
            int x := 1;
            PrintInt(x);
        }
    """, "OK", crlf=True)
    T(c, "crlf_line_comment", """
        // comment with crlf
        void main()
        {
            // another one
            PrintInt(1);
        }
    """, "OK", crlf=True)


# =============================================================================
# 3. Syntax errors: ERROR(line of the first token that cannot be parsed)
# =============================================================================
def syntax():
    c = "03_syntax"

    def body(name, line):
        # `line` must contain the @E marker on the offending line
        T(c, name, """
            class A { int f; int m() { return 1; } }
            array IA = int[];
            int g(int a) { return a; }
            void main()
            {
                int x := 1;
                int y := 2;
                A a := new A;
                IA arr := new int[3];
                %s
            }
        """ % line)

    body("missing_semicolon_same_line", "int z := 5 int w; @E")
    body("missing_semicolon_before_brace", "if (x) { x := 1 } @E")
    body("nested_function", "void h() { PrintInt(1); } @E")
    body("class_inside_function", "class B { int q; } @E")
    body("array_typedef_inside_function", "array B = int[]; @E")
    body("if_without_braces", "if (x) PrintInt(1); @E")
    body("while_without_braces", "while (x) x := 1; @E")
    body("else_without_if", "else { PrintInt(1); } @E")
    body("else_if_chain", "if (x) { PrintInt(1); } else if (y) { PrintInt(2); } @E")
    body("while_with_else", "while (x) { x := 0; } else { x := 1; } @E")
    body("return_new_expression", "return new A; @E")
    body("new_as_call_argument", "PrintInt(new A); @E")
    body("new_inside_binop", "x := 1 + new int[3]; @E")
    body("new_as_statement", "new A; @E")
    body("new_with_parens", "a := new A(); @E")
    body("new_without_type", "a := new; @E")
    body("new_int_literal", "a := new 5; @E")
    body("new_array_empty_size", "arr := new int[]; @E")
    body("new_two_dimensional", "arr := new int[3][4]; @E")
    body("unary_minus_on_variable", "x := -y; @E")
    body("double_minus", "x := --5; @E")
    body("unary_minus_on_parens", "x := -(5); @E")
    body("assign_to_call", "g(1) := 5; @E")
    body("field_of_call_result_lhs", "a.m().f := 5; @E")
    body("field_of_call_result_rhs", "x := a.m().f; @E")
    body("subscript_of_call_result", "x := g(1)[0]; @E")
    body("eq_instead_of_assign", "x = 5; @E")
    body("expression_statement_int", "5; @E")
    body("expression_statement_binop", "x + 1; @E")
    body("expression_statement_var", "x; @E")
    body("multiple_declarators", "int p, q; @E")
    body("c_style_array_decl", "int[] p; @E")
    body("call_trailing_comma", "x := g(1,); @E")
    body("call_leading_comma", "x := g(,1); @E")
    body("call_missing_comma", "x := g(1 2); @E")
    body("unbalanced_paren", "x := (1 + 2; @E")
    body("extra_close_paren", "x := (1 + 2)); @E")
    body("dangling_operator", "x := 1 +; @E")
    body("two_operators", "x := 1 < > 2; @E")
    body("missing_operator", "x := 3 4; @E")
    body("keyword_class_as_id", "int class := 1; @E")
    body("keyword_if_as_id", "int if; @E")
    body("keyword_nil_as_id", "string nil; @E")
    body("keyword_while_as_id", "int while := 2; @E")
    body("keyword_new_as_id", "int new := 2; @E")
    body("keyword_array_as_id", "int array := 2; @E")
    body("empty_if_body", "if (x) { } @E")
    body("empty_while_body", "while (x) { } @E")
    body("empty_else_body", "if (x) { x := 2; } else { } @E")
    body("block_statement", "{ x := 2; } @E")
    body("if_missing_parens", "if x { x := 2; } @E")
    body("while_missing_close_paren", "while (x { x := 2; } @E")
    body("parenthesized_lhs", "(x) := 1; @E")
    body("subscript_unclosed", "arr[1 := 2; @E")
    body("field_missing_name", "a. := 3; @E")
    body("field_dot_number", "a.5 := 3; @E")
    body("trailing_dot_rhs", "x := a.; @E")
    body("subscript_empty", "x := arr[]; @E")
    body("assign_missing_rhs", "x := ; @E")
    body("double_return", "return return; @E")
    body("typed_argument_in_call", "x := g(int x); @E")
    body("nil_field_access", "x := nil.f; @E")
    body("string_literal_field_access", 'x := "abc".f; @E')
    body("int_literal_subscript", "x := 5[0]; @E")
    body("assign_chain", "x := y := 3; @E")
    body("compound_assign", "x += 3; @E")

    T(c, "empty_function_body", """
        int x;
        void f() { } @E
    """)
    T(c, "empty_class_body", """
        int x;
        class A { } @E
    """)
    T(c, "call_statement_at_global_scope", """
        int x;
        PrintInt(5); @E
    """)
    T(c, "assignment_at_global_scope", """
        int x;
        x := 5; @E
    """)
    T(c, "return_at_global_scope", """
        int x;
        return x; @E
    """)
    T(c, "if_at_global_scope", """
        int x;
        if (x) { x := 1; } @E
    """)
    T(c, "stray_semicolon_at_global_scope", """
        int f() { return 1; }
        ; @E
    """)
    T(c, "array_typedef_inside_class", """
        class A
        {
            int x;
            array B = int[]; @E
        }
    """)
    T(c, "class_inside_class", """
        class A
        {
            int x;
            class B { int y; } @E
        }
    """)
    T(c, "statement_inside_class", """
        class A
        {
            int x;
            x := 1; @E
        }
    """)
    T(c, "call_inside_class_body", """
        class A
        {
            int x;
            PrintInt(1); @E
        }
    """)
    T(c, "extends_primitive", """
        class A extends int { int x; } @E
    """)
    T(c, "extends_two_classes", """
        class A { int a; }
        class B { int b; }
        class C extends A, B { int c; } @E
    """)
    T(c, "class_missing_name", """
        int x;
        class extends A { int c; } @E
    """)
    T(c, "extends_missing_name", """
        class A { int a; }
        class B extends { int c; } @E
    """)
    T(c, "array_typedef_missing_brackets", """
        int x;
        array A = int; @E
    """)
    T(c, "array_typedef_with_size", """
        int x;
        array A = int[5]; @E
    """)
    T(c, "array_typedef_missing_name", """
        int x;
        array = int[]; @E
    """)
    T(c, "array_typedef_two_dims", """
        int x;
        array A = int[][]; @E
    """)
    T(c, "param_trailing_comma", """
        int x;
        void f(int a,) { PrintInt(a); } @E
    """)
    T(c, "param_without_type", """
        int x;
        void f(a) { PrintInt(a); } @E
    """)
    T(c, "params_missing_comma", """
        int x;
        void f(int a int b) { PrintInt(a); } @E
    """)
    T(c, "function_missing_parens", """
        int x;
        void f { PrintInt(1); } @E
    """)
    T(c, "keyword_as_function_name", """
        int x;
        void while() { PrintInt(1); } @E
    """)
    T(c, "keyword_as_class_name", """
        int x;
        class if { int y; } @E
    """)
    T(c, "global_var_without_type", """
        int x;
        y := 3; @E
    """)
    T(c, "syntax_error_beats_earlier_semantic_error", """
        void main()
        {
            undefinedVar := 5;
            int x := 1;
            int y := 2;
            x := 1 +; @E
        }
    """)
    T(c, "syntax_error_beats_earlier_type_error", """
        void main()
        {
            string s := 5;
        }
        void other()
        {
            PrintInt(1) PrintInt(2); @E
        }
    """)
    T(c, "syntax_error_deep_in_file", """
        class Node
        {
            int value;
            Node next;
        }
        int len(Node n)
        {
            int count := 0;
            while (n = nil)
            {
                count := count + 1;
                n := n.next;
            }
            return count;
        }
        void main()
        {
            Node n := new Node;
            int k := len(n);
            if (k > 0)
            {
                PrintInt(k) ;
                k := k * * 2; @E
            }
        }
    """)
    T(c, "syntax_error_after_multiline_comment", """
        /* this comment
           spans
           four lines */
        void main()
        {
            int x := 1;
            x := (x; @E
        }
    """)


# =============================================================================
# 4. Declarations, type names and void
# =============================================================================
def declarations():
    c = "04_declarations"
    T(c, "void_global_var", """
        int x;
        void v; @E
    """)
    T(c, "void_global_var_with_init", """
        void v := nil; @E
    """)
    T(c, "void_local_var", """
        void main()
        {
            int x := 1;
            void v; @E
        }
    """)
    T(c, "void_param", """
        int x;
        void f(void p) { return; } @E
    """)
    T(c, "void_second_param", """
        int x;
        void f(int a, void p) { return; } @E
    """)
    T(c, "void_field", """
        class A
        {
            int x;
            void v; @E
        }
    """)
    T(c, "void_array_typedef", """
        int x;
        array VA = void[]; @E
    """)
    T(c, "new_void_array", """
        array IA = int[];
        void main()
        {
            IA a := new void[3]; @E
        }
    """)
    T(c, "new_void_object", """
        class A { int x; }
        void main()
        {
            A a := new void; @E
        }
    """)
    T(c, "new_int_object", """
        void main()
        {
            int x := new int; @E
        }
    """)
    T(c, "new_string_object", """
        void main()
        {
            string s := new string; @E
        }
    """)
    T(c, "new_array_typedef_without_size", """
        array IA = int[];
        void main()
        {
            IA a := new IA; @E
        }
    """)
    T(c, "new_undefined_class", """
        void main()
        {
            int x := 1;
            x := new Nope; @E
        }
    """)
    T(c, "new_undefined_array_elem", """
        array IA = int[];
        void main()
        {
            IA a := new Nope[3]; @E
        }
    """)
    T(c, "new_function_name", """
        class A { int x; }
        void f() { return; }
        void main()
        {
            A a := new f; @E
        }
    """)
    T(c, "new_variable_name", """
        class A { int x; }
        void main()
        {
            A b := nil;
            A a := new b; @E
        }
    """)
    T(c, "undefined_type_global", """
        int x;
        Foo y; @E
    """)
    T(c, "undefined_type_local", """
        void main()
        {
            int x;
            Foo y; @E
        }
    """)
    T(c, "undefined_type_param", """
        int x;
        void f(Foo p) { return; } @E
    """)
    T(c, "undefined_type_return", """
        int x;
        Foo f() { return nil; } @E
    """)
    T(c, "undefined_type_field", """
        class A
        {
            int x;
            Foo y; @E
        }
    """)
    T(c, "undefined_type_array_elem", """
        int x;
        array FA = Foo[]; @E
    """)
    T(c, "capitalized_int_is_not_a_type", """
        int x;
        Int y; @E
    """)
    T(c, "global_var_type_defined_later", """
        int x;
        A a; @E
        class A { int f; }
    """)
    T(c, "param_type_defined_later", """
        int x;
        void f(A a) { return; } @E
        class A { int f; }
    """)
    T(c, "return_type_defined_later", """
        int x;
        A f() { return nil; } @E
        class A { int f; }
    """)
    T(c, "array_elem_defined_later", """
        int x;
        array AA = A[]; @E
        class A { int f; }
    """)
    T(c, "local_type_defined_later", """
        void main()
        {
            int x := 1;
            IA a := nil; @E
        }
        array IA = int[];
    """)
    T(c, "variable_used_as_type", """
        void main()
        {
            int x := 1;
            x y; @E
        }
    """)
    T(c, "global_variable_used_as_type", """
        int x;
        x y; @E
    """)
    T(c, "function_used_as_type", """
        void f() { return; }
        f y; @E
    """)
    T(c, "library_function_used_as_type", """
        int x;
        PrintInt y; @E
    """)
    T(c, "function_used_as_param_type", """
        void f() { return; }
        void g(f p) { return; } @E
    """)
    T(c, "array_typedef_of_variable", """
        int x;
        array XA = x[]; @E
    """)
    T(c, "array_typedef_of_itself", """
        int x;
        array R = R[]; @E
    """)
    T(c, "class_extends_itself", """
        int x;
        class A extends A { int y; } @E
    """)
    T(c, "class_extends_undefined", """
        int x;
        class A extends Nope { int y; } @E
    """)
    T(c, "class_extends_array_type", """
        array IA = int[];
        class A extends IA { int y; } @E
    """)
    T(c, "class_extends_variable", """
        int x;
        class A extends x { int y; } @E
    """)
    T(c, "class_extends_function", """
        void f() { return; }
        class A extends f { int y; } @E
    """)
    T(c, "class_extends_library_function", """
        int x;
        class A extends PrintInt { int y; } @E
    """)
    T(c, "duplicate_global_var", """
        int x;
        string x; @E
    """)
    T(c, "duplicate_global_var_same_type", """
        int x;
        int x; @E
    """)
    T(c, "duplicate_function", """
        void f() { return; }
        void f() { return; } @E
    """)
    T(c, "duplicate_function_different_signature", """
        void f() { return; }
        int f(int a) { return a; } @E
    """)
    T(c, "duplicate_class", """
        class A { int x; }
        class A { int y; } @E
    """)
    T(c, "duplicate_array_typedef", """
        array A = int[];
        array A = string[]; @E
    """)
    T(c, "function_named_like_global_var", """
        int f;
        void f() { return; } @E
    """)
    T(c, "global_var_named_like_function", """
        void f() { return; }
        int f; @E
    """)
    T(c, "class_named_like_function", """
        void f() { return; }
        class f { int x; } @E
    """)
    T(c, "function_named_like_class", """
        class A { int x; }
        void A() { return; } @E
    """)
    T(c, "global_var_named_like_class", """
        class A { int x; }
        int A; @E
    """)
    T(c, "class_named_like_global_var", """
        int A;
        class A { int x; } @E
    """)
    T(c, "array_named_like_class", """
        class A { int x; }
        array A = int[]; @E
    """)
    T(c, "class_named_like_array", """
        array A = int[];
        class A { int x; } @E
    """)
    T(c, "array_named_like_global_var", """
        int A;
        array A = int[]; @E
    """)
    T(c, "global_var_named_like_array", """
        array A = int[];
        string A; @E
    """)
    T(c, "array_named_like_function", """
        void A() { return; }
        array A = int[]; @E
    """)
    T(c, "function_named_PrintInt", """
        int x;
        void PrintInt(int i) { return; } @E
    """)
    T(c, "function_named_PrintString", """
        int x;
        void PrintString(string s) { return; } @E
    """)
    T(c, "global_var_named_PrintInt", """
        int x;
        int PrintInt; @E
    """)
    T(c, "global_var_named_PrintString", """
        int x;
        string PrintString := "a"; @E
    """)
    T(c, "class_named_PrintInt", """
        int x;
        class PrintInt { int y; } @E
    """)
    T(c, "array_named_PrintString", """
        int x;
        array PrintString = int[]; @E
    """)
    T(c, "valid_basic_declarations", """
        int a;
        int b := 5;
        int c := -5;
        string d;
        string e := "hello";
        class A { int x; }
        A f;
        A g := nil;
        A h := new A;
        array IA = int[];
        IA i;
        IA j := nil;
        IA k := new int[10];
        void main() { PrintInt(b); }
    """)
    T(c, "valid_types_for_returns_and_params", """
        class A { int x; }
        array IA = int[];
        array AA = A[];
        array IAA = IA[];
        void f0() { return; }
        int f1(int a) { return a; }
        string f2(string s) { return s; }
        A f3(A a) { return a; }
        IA f4(IA a) { return a; }
        AA f5(AA a) { return a; }
        IAA f6(IAA a, IA b, A c, string d, int e) { return a; }
    """)
    T(c, "global_init_uses_previous_global", """
        int a := 5;
        int b := a + 1;
        string s := "x";
        string t := s + s;
        int c := a * b - 3;
    """)
    T(c, "global_init_uses_later_global", """
        int a := 5;
        int b := c + 1; @E
        int c := 3;
    """)
    T(c, "global_init_self_reference", """
        int a := 5;
        int b := b; @E
    """)
    T(c, "global_init_calls_previous_function", """
        int f() { return 7; }
        int a := f();
        string g(int n) { return "s"; }
        string b := g(a);
    """)
    T(c, "global_init_calls_later_function", """
        int x;
        int a := f(); @E
        int f() { return 7; }
    """)
    T(c, "global_init_type_mismatch", """
        int x;
        string s := 5; @E
    """)
    T(c, "global_init_field_access", """
        class A { int v; }
        A obj := new A;
        int x := obj.v;
    """)
    T(c, "global_init_void_call", """
        void f() { return; }
        int x := f(); @E
    """)


# =============================================================================
# 5. Classes: allocation, member access, ordering, method calls
# =============================================================================
def classes():
    c = "05_classes"
    PRE = """
        class Father
        {
            int i;
            string name;
            int getI() { return i; }
            string getName() { return name; }
            void setI(int v) { i := v; }
        }
        class Son extends Father
        {
            int j;
            Son next;
            int sum(int a, int b) { return a + b + i + j; }
        }
        class GrandSon extends Son
        {
            string k;
        }
        class Other { int i; }
        array IA = int[];
    """

    def prog(name, body):
        T(c, name, PRE + """
        void main()
        {
            Father f := new Father;
            Son s := new Son;
            GrandSon g := new GrandSon;
            Other o := new Other;
            IA arr := new int[3];
            int x := 0;
            string str := "a";
            %s
        }
        """ % body)

    prog("field_access_own", "x := f.i; str := f.name;")
    prog("field_access_inherited_one_level", "x := s.i; str := s.name;")
    prog("field_access_inherited_two_levels", "x := g.i + g.j; str := g.name + g.k;")
    prog("field_access_chain", "s.next.next.j := 5; x := s.next.next.next.i;")
    prog("method_call_own", "x := f.getI(); f.setI(3); str := f.getName();")
    prog("method_call_inherited", "x := g.getI(); g.setI(4); x := g.sum(1, 2);")
    prog("method_call_via_chain", "x := s.next.sum(1, s.next.j);")
    prog("method_call_as_statement_discarding_result", "f.getI(); s.sum(1, 2);")
    prog("field_undefined", "x := f.nope; @E")
    prog("field_of_subclass_via_father", "x := f.j; @E")
    prog("field_of_grandson_via_son", "str := s.k; @E")
    prog("field_access_on_int", "x := x.i; @E")
    prog("field_access_on_string", "x := str.i; @E")
    prog("field_access_on_array", "x := arr.i; @E")
    prog("field_access_on_int_field", "x := s.j.i; @E")
    prog("field_access_wrong_result_type", "str := f.i; @E")
    prog("field_access_wrong_result_type_inherited", "x := g.name; @E")
    prog("assign_field_wrong_type", "f.i := \"a\"; @E")
    prog("assign_field_inherited_wrong_type", "g.name := 5; @E")
    prog("method_used_as_field", "x := f.getI; @E")
    prog("method_assigned_to", "f.getI := 3; @E")
    prog("field_used_as_method", "x := f.i(); @E")
    prog("undefined_method", "x := f.nope(); @E")
    prog("method_of_subclass_via_father", "x := f.sum(1, 2); @E")
    prog("method_call_on_int", "x := x.getI(); @E")
    prog("method_call_on_string", "x := str.getI(); @E")
    prog("method_call_on_array", "x := arr.getI(); @E")
    prog("method_call_wrong_result_type", "str := f.getI(); @E")
    prog("method_call_void_result_used", "x := f.setI(1); @E")
    prog("method_call_too_few_args", "x := s.sum(1); @E")
    prog("method_call_too_many_args", "x := s.sum(1, 2, 3); @E")
    prog("method_call_no_args_given", "x := s.sum(); @E")
    prog("method_call_args_to_nullary", "x := f.getI(1); @E")
    prog("method_call_first_arg_wrong_type", "x := s.sum(\"a\", 2); @E")
    prog("method_call_second_arg_wrong_type", "x := s.sum(1, str); @E")
    prog("method_call_nil_arg_for_int", "f.setI(nil); @E")
    prog("unrelated_class_field_same_name", "x := o.i; x := f.i;")
    prog("unrelated_class_method_missing", "x := o.getI(); @E")
    prog("new_class_assign", "f := new Father; f := new Son; f := new GrandSon; s := new GrandSon;")
    prog("new_father_to_son", "s := new Father; @E")
    prog("new_other_to_father", "f := new Other; @E")
    prog("new_array_type_as_class", "f := new IA; @E")
    prog("object_field_assigned_object", "s.next := g; s.next := s; s.next := nil;")
    prog("object_field_assigned_father", "s.next := f; @E")

    T(c, "class_with_field_of_own_type", """
        class Node
        {
            int v;
            Node next;
            Node prev := nil;
        }
        void main()
        {
            Node n := new Node;
            n.next := new Node;
            n.next.prev := n;
            n.next.next := n.next.prev;
        }
    """)
    T(c, "method_param_and_return_of_own_type", """
        class Node
        {
            int v;
            Node link(Node other) { return other; }
            Node make() { Node n := new Node; return n; }
        }
    """)
    T(c, "method_uses_field_defined_earlier", """
        class A
        {
            int x;
            string s;
            void f() { x := x + 1; s := s + "a"; PrintInt(x); }
        }
    """)
    T(c, "method_assigns_field_defined_later", """
        class A
        {
            int x;
            void f() { y := 1; } @E
            int y;
        }
    """)
    T(c, "method_calls_method_defined_earlier", """
        class A
        {
            int f() { return 1; }
            int g() { return f() + 1; }
        }
    """)
    T(c, "method_calls_itself_recursively", """
        class A
        {
            int fact(int n)
            {
                if (n < 2) { return 1; }
                return n * fact(n - 1);
            }
        }
    """)
    T(c, "method_calls_method_defined_later", """
        class A
        {
            int g() { return f() + 1; } @E
            int f() { return 1; }
        }
    """)
    T(c, "method_accesses_later_field_via_object", """
        class A
        {
            A other;
            int f() { return other.later; } @E
            int later;
        }
    """)
    T(c, "method_calls_later_method_via_object", """
        class A
        {
            A other;
            int f() { return other.g(); } @E
            int g() { return 1; }
        }
    """)
    T(c, "method_accesses_earlier_field_via_object", """
        class A
        {
            int early;
            A other;
            int f() { return other.early + other.f(); }
        }
    """)
    T(c, "method_uses_inherited_field", """
        class Father { int x; string s; }
        class Son extends Father
        {
            void f() { x := 5; s := "b"; PrintInt(x); }
        }
    """)
    T(c, "method_uses_grandfather_field", """
        class G { int x; }
        class F extends G { int y; }
        class S extends F
        {
            int f() { return x + y; }
        }
    """)
    T(c, "method_calls_inherited_method", """
        class Father { int get() { return 1; } }
        class Son extends Father
        {
            int f() { return get() + 1; }
        }
    """)
    T(c, "method_calls_grandfather_method", """
        class G { int get() { return 1; } }
        class F extends G { int y; }
        class S extends F
        {
            int f() { return get() + y; }
        }
    """)
    T(c, "inherited_field_wrong_type_in_method", """
        class Father { int x; }
        class Son extends Father
        {
            void f() { x := "s"; } @E
        }
    """)
    T(c, "inherited_method_wrong_arity_in_method", """
        class Father { int get(int a) { return a; } }
        class Son extends Father
        {
            int f() { return get(); } @E
        }
    """)
    T(c, "method_of_other_class_by_bare_name", """
        class A { int helper() { return 1; } }
        class B
        {
            int f() { return helper(); } @E
        }
    """)
    T(c, "method_called_by_bare_name_from_global_function", """
        class A { int helper() { return 1; } }
        int f() { return helper(); } @E
    """)
    T(c, "field_by_bare_name_from_global_function", """
        class A { int fieldX; }
        int f() { return fieldX; } @E
    """)
    T(c, "new_inside_own_method", """
        class A
        {
            int v;
            A clone() { A a := new A; a.v := v; return a; }
        }
    """)
    T(c, "new_class_defined_later", """
        int x;
        void f() { int y := 1; Later l := new Later; } @E
        class Later { int z; }
    """)
    T(c, "field_initializers_constants", """
        class A
        {
            int a := 5;
            int b := -5;
            int c := 0;
            string s := "abc";
            string e := "";
            A self := nil;
        }
    """)
    T(c, "field_initializer_wrong_type_int", """
        class A
        {
            int x;
            int a := "five"; @E
        }
    """)
    T(c, "field_initializer_wrong_type_string", """
        class A
        {
            int x;
            string a := 5; @E
        }
    """)
    T(c, "field_initializer_nil_for_int", """
        class A
        {
            int x;
            int a := nil; @E
        }
    """)
    T(c, "field_initializer_nil_for_string", """
        class A
        {
            int x;
            string a := nil; @E
        }
    """)
    T(c, "field_initializer_nil_for_array", """
        array IA = int[];
        class A
        {
            IA a := nil;
        }
    """)
    T(c, "array_field", """
        array IA = int[];
        class A
        {
            IA data;
            int first() { return data[0]; }
            void init(int n) { data := new int[n]; }
        }
    """)
    T(c, "two_classes_same_field_names", """
        class A { int x; string s; int f() { return x; } }
        class B { string x; int s; string f() { return x; } }
        void main()
        {
            A a := new A;
            B b := new B;
            int i := a.x + b.s;
            string t := b.x + a.s + b.f();
        }
    """)
    T(c, "sibling_classes_override_same_method", """
        class Animal { string sound() { return "x"; } }
        class Dog extends Animal { string sound() { return "woof"; } }
        class Cat extends Animal { string sound() { return "meow"; } }
        void main()
        {
            Animal a := new Dog;
            a := new Cat;
            PrintString(a.sound());
        }
    """)
    T(c, "sibling_class_assignment", """
        class Animal { int x; }
        class Dog extends Animal { int d; }
        class Cat extends Animal { int c; }
        void main()
        {
            Dog d := new Dog;
            Cat c := d; @E
        }
    """)
    T(c, "class_name_used_as_value", """
        class A { int x; }
        void main()
        {
            int y := 1;
            PrintInt(A); @E
        }
    """)
    T(c, "class_name_called_as_function", """
        class A { int x; }
        void main()
        {
            int y := 1;
            A(); @E
        }
    """)
    T(c, "class_name_assigned_to", """
        class A { int x; }
        void main()
        {
            int y := 1;
            A := nil; @E
        }
    """)
    T(c, "field_access_on_class_name", """
        class A { int x; }
        void main()
        {
            int y := 1;
            y := A.x; @E
        }
    """)
    T(c, "field_named_like_global_var", """
        int x := 5;
        class A { string x; }
    """)
    T(c, "field_named_like_global_function", """
        int f() { return 1; }
        class A { string f; }
    """)
    T(c, "method_named_like_global_var", """
        int v := 5;
        class A { string v() { return "a"; } }
    """)
    T(c, "member_access_through_param", """
        class A { int x; A next; }
        int f(A a) { return a.x + a.next.x; }
        int g(A a) { return a.y; } @E
    """)
    T(c, "class_declared_after_use_in_function_body", """
        void main()
        {
            int y := 1;
            B b := nil; @E
        }
        class B { int x; }
    """)
    T(c, "father_method_called_on_son_returns_father_type", """
        class Father { Father self() { return nil; } }
        class Son extends Father { int j; }
        void main()
        {
            Son s := new Son;
            Father f := s.self();
            Son t := s.self(); @E
        }
    """)


# =============================================================================
# 6. Overriding, overloading and member shadowing
# =============================================================================
def overriding():
    c = "06_overriding"
    T(c, "override_same_signature_different_param_names", """
        class Father { int f(int a, string b) { return a; } }
        class Son extends Father { int f(int x, string y) { return x + 1; } }
    """)
    T(c, "override_void_method", """
        class Father { void f() { PrintInt(1); } }
        class Son extends Father { void f() { PrintInt(2); } }
    """)
    T(c, "override_class_typed_signature", """
        class Father { Father f(Father a) { return a; } }
        class Son extends Father { Father f(Father b) { return nil; } }
    """)
    T(c, "override_array_typed_signature", """
        array IA = int[];
        class Father { IA f(IA a) { return a; } }
        class Son extends Father { IA f(IA b) { return nil; } }
    """)
    T(c, "override_grandfather_method", """
        class G { int f(int a) { return a; } }
        class F extends G { int y; }
        class S extends F { int f(int b) { return b; } }
    """)
    T(c, "override_at_every_level", """
        class G { int f() { return 1; } }
        class F extends G { int f() { return 2; } }
        class S extends F { int f() { return 3; } }
        void main()
        {
            G g := new S;
            PrintInt(g.f());
        }
    """)
    T(c, "override_return_int_vs_void", """
        class Father { int f() { return 1; } }
        class Son extends Father { void f() { return; } } @E
    """)
    T(c, "override_return_void_vs_int", """
        class Father { void f() { return; } }
        class Son extends Father { int f() { return 1; } } @E
    """)
    T(c, "override_return_int_vs_string", """
        class Father { int f() { return 1; } }
        class Son extends Father { string f() { return "a"; } } @E
    """)
    T(c, "override_return_subclass", """
        class Father { Father f() { return nil; } }
        class Son extends Father { Son f() { return nil; } } @E
    """)
    T(c, "override_return_superclass", """
        class G { int x; }
        class Father extends G { Father f() { return nil; } }
        class Son extends Father { G f() { return nil; } } @E
    """)
    T(c, "override_return_different_array_typedef", """
        array IA = int[];
        array IB = int[];
        class Father { IA f() { return nil; } }
        class Son extends Father { IB f() { return nil; } } @E
    """)
    T(c, "override_extra_param", """
        class Father { int f(int a) { return a; } }
        class Son extends Father { int f(int a, int b) { return a; } } @E
    """)
    T(c, "override_missing_param", """
        class Father { int f(int a, int b) { return a; } }
        class Son extends Father { int f(int a) { return a; } } @E
    """)
    T(c, "override_no_params_vs_one", """
        class Father { int f() { return 1; } }
        class Son extends Father { int f(int a) { return a; } } @E
    """)
    T(c, "override_param_type_changed", """
        class Father { int f(int a) { return a; } }
        class Son extends Father { int f(string a) { return 1; } } @E
    """)
    T(c, "override_params_swapped", """
        class Father { int f(int a, string b) { return a; } }
        class Son extends Father { int f(string b, int a) { return a; } } @E
    """)
    T(c, "override_param_subclass", """
        class Father { int f(Father a) { return 1; } }
        class Son extends Father { int f(Son a) { return 1; } } @E
    """)
    T(c, "override_param_superclass", """
        class G { int x; }
        class Father extends G { int f(Father a) { return 1; } }
        class Son extends Father { int f(G a) { return 1; } } @E
    """)
    T(c, "override_param_different_array_typedef", """
        array IA = int[];
        array IB = int[];
        class Father { int f(IA a) { return 1; } }
        class Son extends Father { int f(IB a) { return 1; } } @E
    """)
    T(c, "override_grandfather_mismatch", """
        class G { int f(int a) { return a; } }
        class F extends G { int y; }
        class S extends F { string f(int a) { return "s"; } } @E
    """)
    T(c, "override_overridden_mismatch_vs_father", """
        class G { int f() { return 1; } }
        class F extends G { int f() { return 2; } }
        class S extends F { int f(int a) { return 3; } } @E
    """)
    T(c, "overload_same_signature_same_class", """
        class A
        {
            void f() { return; }
            void f() { return; } @E
        }
    """)
    T(c, "overload_different_return_same_class", """
        class A
        {
            void f() { return; }
            int f() { return 1; } @E
        }
    """)
    T(c, "overload_in_subclass_after_override", """
        class Father { int f() { return 1; } }
        class Son extends Father
        {
            int f() { return 2; }
            int f(int a) { return a; } @E
        }
    """)
    T(c, "duplicate_field_same_class", """
        class A
        {
            int x;
            int x; @E
        }
    """)
    T(c, "duplicate_field_different_type_same_class", """
        class A
        {
            int x;
            string x; @E
        }
    """)
    T(c, "field_after_method_same_name", """
        class A
        {
            int f() { return 1; }
            int f; @E
        }
    """)
    T(c, "method_after_field_same_name", """
        class A
        {
            string f;
            string f() { return "a"; } @E
        }
    """)
    T(c, "field_shadows_father_field_same_type", """
        class Father { int x; }
        class Son extends Father
        {
            int x; @E
        }
    """)
    T(c, "field_shadows_grandfather_field", """
        class G { int x; }
        class F extends G { int y; }
        class S extends F
        {
            int x; @E
        }
    """)
    T(c, "field_shadows_father_method", """
        class Father { int f() { return 1; } }
        class Son extends Father
        {
            int f; @E
        }
    """)
    T(c, "field_shadows_grandfather_method", """
        class G { void f() { return; } }
        class F extends G { int y; }
        class S extends F
        {
            string f; @E
        }
    """)
    T(c, "method_shadows_father_field", """
        class Father { int f; }
        class Son extends Father
        {
            int f() { return 1; } @E
        }
    """)
    T(c, "method_shadows_grandfather_field", """
        class G { string f; }
        class F extends G { int y; }
        class S extends F
        {
            void f() { return; } @E
        }
    """)
    T(c, "sibling_classes_same_field_names", """
        class Father { int x; }
        class Son1 extends Father { int y; }
        class Son2 extends Father { string y; }
    """)
    T(c, "subclass_new_method_new_field", """
        class Father { int x; int f() { return x; } }
        class Son extends Father
        {
            int y;
            int g() { return f() + y + x; }
        }
        void main()
        {
            Son s := new Son;
            PrintInt(s.g() + s.f() + s.x + s.y);
        }
    """)
    T(c, "override_called_via_father_reference", """
        class Father { int f(int a) { return a; } }
        class Son extends Father { int f(int a) { return a * 2; } }
        void main()
        {
            Father x := new Son;
            int r := x.f(3);
            string bad := x.f(3); @E
        }
    """)


# =============================================================================
# 7. Arrays
# =============================================================================
def arrays():
    c = "07_arrays"
    PRE = """
        class Father { int i; }
        class Son extends Father { int j; }
        array IA = int[];
        array IB = int[];
        array SA = string[];
        array FA = Father[];
        array SonA = Son[];
        array IAA = IA[];
    """

    def prog(name, body):
        T(c, name, PRE + """
        void main()
        {
            IA ia := new int[5];
            IB ib := new int[5];
            SA sa := new string[5];
            FA fa := new Father[5];
            SonA sona := new Son[5];
            IAA m := new IA[5];
            Father f := new Father;
            Son s := new Son;
            int n := 3;
            string str := "a";
            %s
        }
        """ % body)

    prog("typedef_and_alloc_all_kinds", "m[0] := new int[2]; m[0][1] := 5; n := m[0][1];")
    prog("new_int_array_to_other_int_typedef", "ib := new int[n];")
    prog("new_int_array_to_string_array", "sa := new int[3]; @E")
    prog("new_string_array_to_int_array", "ia := new string[3]; @E")
    prog("new_son_array_to_father_array", "fa := new Son[3]; @E")
    prog("new_father_array_to_son_array", "sona := new Father[3]; @E")
    prog("new_father_array_to_father_array", "fa := new Father[n + 1];")
    prog("new_typedef_elem_to_int_array", "ia := new IA[3]; @E")
    prog("new_int_array_to_2d", "m := new int[3]; @E")
    prog("new_ia_array_to_2d", "m := new IA[n];")
    prog("new_ib_array_to_2d", "m := new IB[3]; @E")
    prog("new_array_to_int_var", "n := new int[3]; @E")
    prog("new_array_to_class_var", "f := new Father[3]; @E")
    prog("size_zero", "ia := new int[0]; @E")
    prog("size_negative", "ia := new int[-1]; @E")
    prog("size_negative_large", "ia := new int[-32767]; @E")
    prog("size_zero_parenthesized", "ia := new int[(0)]; @E")
    prog("size_zero_class_elem", "fa := new Father[0]; @E")
    prog("size_one", "ia := new int[1];")
    prog("size_max", "ia := new int[32767];")
    prog("size_variable", "ia := new int[n];")
    prog("size_expression", "ia := new int[n * 2 - 7];")
    prog("size_array_element", "ia := new int[ia[0]];")
    prog("size_method_result", "ia := new int[n + f.i];")
    prog("size_string", "ia := new int[str]; @E")
    prog("size_string_literal", "ia := new int[\"abc\"]; @E")
    prog("size_nil", "ia := new int[nil]; @E")
    prog("size_object", "ia := new int[f]; @E")
    prog("size_array", "ia := new int[ib]; @E")
    prog("subscript_zero", "n := ia[0];")
    prog("subscript_positive_literal", "n := ia[4] + ia[100];")
    prog("subscript_variable", "n := ia[n];")
    prog("subscript_expression", "n := ia[n - 10];")
    prog("subscript_negative_literal_read", "n := ia[-1]; @E")
    prog("subscript_negative_literal_write", "ia[-3] := 1; @E")
    prog("subscript_negative_literal_2d", "n := m[0][-2]; @E")
    prog("subscript_minus_zero", "n := ia[-0];")
    prog("subscript_string", "n := ia[str]; @E")
    prog("subscript_string_literal", "n := ia[\"a\"]; @E")
    prog("subscript_nil", "n := ia[nil]; @E")
    prog("subscript_object", "n := ia[f]; @E")
    prog("subscript_array", "n := ia[ib]; @E")
    prog("subscript_on_int", "n := n[0]; @E")
    prog("subscript_on_string", "str := str[0]; @E")
    prog("subscript_on_object", "n := f[0]; @E")
    prog("subscript_twice_on_1d", "n := ia[0][0]; @E")
    prog("subscript_result_type_int", "str := ia[0]; @E")
    prog("subscript_result_type_string", "n := sa[0]; @E")
    prog("subscript_result_type_object", "n := fa[0]; @E")
    prog("subscript_result_type_row", "n := m[0]; @E")
    prog("subscript_2d_result_row", "ia := m[1]; ib := new int[2];")
    prog("subscript_2d_row_to_other_typedef", "ib := m[1]; @E")
    prog("element_assign_int", "ia[0] := 5; ia[n] := ia[1] + 2;")
    prog("element_assign_string_to_int", "ia[0] := \"a\"; @E")
    prog("element_assign_nil_to_int", "ia[0] := nil; @E")
    prog("element_assign_string", "sa[2] := str + \"b\";")
    prog("element_assign_son_into_father_array", "fa[0] := s; fa[1] := new Son; fa[2] := nil;")
    prog("element_assign_father_into_son_array", "sona[0] := f; @E")
    prog("element_assign_new_father_into_son_array", "sona[0] := new Father; @E")
    prog("element_field_access", "fa[0].i := 3; n := sona[1].j + sona[1].i;")
    prog("element_field_missing", "n := fa[0].j; @E")
    prog("named_array_assign_same_typedef", "IA other := ia; other := nil; ia := other;")
    prog("named_array_assign_other_typedef", "ia := ib; @E")
    prog("named_array_assign_son_array_to_father_array", "fa := sona; @E")
    prog("named_array_eq_same_typedef", "n := ia = ia;")
    prog("named_array_eq_other_typedef", "n := ia = ib; @E")
    prog("named_array_eq_nil", "n := ia = nil; n := nil = fa;")
    prog("array_to_int", "n := ia; @E")
    prog("int_to_array", "ia := n; @E")
    prog("array_to_object", "f := fa; @E")
    prog("array_in_condition", "if (ia) { n := 1; } @E")

    T(c, "typedef_of_string_class_and_array", PRE + """
        array SAA = SA[];
        array FAA = FA[];
    """)
    T(c, "typedef_array_of_undefined_array", """
        array IA = int[];
        array AA = IB[]; @E
    """)
    T(c, "typedef_later_array", """
        array AA = IA[]; @E
        array IA = int[];
    """)
    T(c, "array_param_wrong_typedef", PRE + """
        int sum(IA a) { return a[0]; }
        void main()
        {
            IB b := new int[3];
            int r := sum(b); @E
        }
    """)
    T(c, "array_param_new_not_allowed_syntax", PRE + """
        int sum(IA a) { return a[0]; }
        void main()
        {
            int r := sum(new int[3]); @E
        }
    """)
    T(c, "array_return_same_typedef", PRE + """
        IA make(int n) { IA a := new int[n]; return a; }
        IA copy(IA a) { return a; }
        IB other() { IB b := nil; return b; }
    """)
    T(c, "array_return_other_typedef", PRE + """
        IA make() { IB b := new int[3]; return b; } @E
    """)
    T(c, "array_of_arrays_full", """
        array Row = int[];
        array Mat = Row[];
        array Cube = Mat[];
        void main()
        {
            Cube c := new Mat[2];
            c[0] := new Row[2];
            c[0][0] := new int[2];
            c[0][0][0] := 7;
            int x := c[0][0][0] + c[1][1][1];
            Row r := c[0][1];
            Mat mm := c[1];
        }
    """)
    T(c, "array_of_arrays_wrong_depth", """
        array Row = int[];
        array Mat = Row[];
        array Cube = Mat[];
        void main()
        {
            Cube c := new Mat[2];
            c[0][0] := new Row[2]; @E
        }
    """)
    T(c, "global_array_alloc", """
        array IA = int[];
        IA g := new int[10];
        int first := g[0];
    """)
    T(c, "global_array_alloc_zero", """
        array IA = int[];
        IA g := new int[0]; @E
    """)
    T(c, "field_array_alloc_in_method", """
        array IA = int[];
        class A
        {
            IA data;
            void init() { data := new int[-4]; } @E
        }
    """)
    T(c, "class_array_of_subclass_elements_used", PRE + """
        int total(FA arr, int n)
        {
            int i := 0;
            int t := 0;
            while (i < n) { t := t + arr[i].i; i := i + 1; }
            return t;
        }
        void main()
        {
            FA fa := new Father[2];
            fa[0] := new Son;
            fa[1] := new Father;
            PrintInt(total(fa, 2));
        }
    """)


# =============================================================================
# 8-12. Systematic compatibility matrices
# =============================================================================
CLASSES = {"Father": None, "Son": "Father", "GrandSon": "Son", "Other": None}
ARRAYS = {"IntArr": "int", "IntArr2": "int", "FatherArr": "Father", "SonArr": "Son", "StrArr": "string"}
PRIMS = ("int", "string")


def is_sub(a, b):
    while a is not None:
        if a == b:
            return True
        a = CLASSES[a]
    return False


def assignable(t, s):
    if s == "void":
        return False
    if s == "nil":
        return t in CLASSES or t in ARRAYS
    if s.startswith("new:"):
        return t in ARRAYS and ARRAYS[t] == s[4:]
    if t in PRIMS:
        return t == s
    if t in CLASSES:
        return s in CLASSES and is_sub(s, t)
    if t in ARRAYS:
        return t == s
    raise ValueError(t)


def comparable(a, b):
    if "void" in (a, b):
        return False
    if a == "nil" and b == "nil":
        return None
    if a == "nil":
        return b in CLASSES or b in ARRAYS
    if b == "nil":
        return a in CLASSES or a in ARRAYS
    if a in PRIMS or b in PRIMS:
        return a == b
    if a in CLASSES and b in CLASSES:
        return is_sub(a, b) or is_sub(b, a)
    if a in ARRAYS and b in ARRAYS:
        return a == b
    return False


TYPES = ["int", "string", "Father", "Son", "GrandSon", "Other", "IntArr", "IntArr2", "FatherArr", "SonArr", "StrArr"]
LOCAL = {"int": "i", "string": "s", "Father": "f", "Son": "so", "GrandSon": "g", "Other": "o",
         "IntArr": "ia", "IntArr2": "ib", "FatherArr": "fa", "SonArr": "sa", "StrArr": "sta"}
EXPRS = [("i", "int"), ("7", "int"), ("-7", "int"), ("s", "string"), ('"abc"', "string"),
         ("f", "Father"), ("so", "Son"), ("g", "GrandSon"), ("o", "Other"),
         ("ia", "IntArr"), ("ib", "IntArr2"), ("fa", "FatherArr"), ("sa", "SonArr"), ("sta", "StrArr"),
         ("nil", "nil"), ("v()", "void"), ("ri()", "int"), ("rs()", "string"), ("rf()", "Father"),
         ("rso()", "Son"), ("h.fint", "int"), ("h.fSon", "Son"), ("fa[0]", "Father"), ("sta[1]", "string")]
NEWS = [("new Father", "Father"), ("new Son", "Son"), ("new GrandSon", "GrandSon"), ("new Other", "Other"),
        ("new int[3]", "new:int"), ("new string[3]", "new:string"), ("new Father[3]", "new:Father"),
        ("new Son[3]", "new:Son")]
CORE = [e for e in EXPRS if e[0] in ("i", "s", "f", "so", "g", "o", "ia", "ib", "fa", "sa", "sta", "nil", "v()")]

MATRIX_PRELUDE = """
class Father { int i; }
class Son extends Father { int j; }
class GrandSon extends Son { int k; }
class Other { int o; }
array IntArr = int[];
array IntArr2 = int[];
array FatherArr = Father[];
array SonArr = Son[];
array StrArr = string[];
class Holder
{
    int fint; string fstring; Father fFather; Son fSon; GrandSon fGrandSon; Other fOther;
    IntArr fIntArr; IntArr2 fIntArr2; FatherArr fFatherArr; SonArr fSonArr; StrArr fStrArr;
}
void v() { return; }
int ri() { return 1; }
string rs() { return "a"; }
Father rf() { return nil; }
Son rso() { return nil; }
""" + "".join("void take%s(%s p) { return; }\n" % (t, t) for t in TYPES)

LOCALS = """
    int i := 1;
    string s := "s";
    Father f := nil;
    Son so := nil;
    GrandSon g := nil;
    Other o := nil;
    IntArr ia := nil;
    IntArr2 ib := nil;
    FatherArr fa := nil;
    SonArr sa := nil;
    StrArr sta := nil;
    Holder h := new Holder;
"""


def safe(e):
    return (e.replace('"', "q").replace("[", "_").replace("]", "").replace("()", "call")
            .replace(" ", "_").replace(".", "_").replace("-", "neg"))


def matrix_program(cat, name, ret, line, ok):
    src = MATRIX_PRELUDE + "%s test()\n{%s    %s%s\n}\n" % (ret, LOCALS, line, "" if ok else " @E")
    T(cat, name, src)


def matrices():
    c = "08_matrix_assign"
    for t in TYPES:
        for e, et in EXPRS + NEWS:
            matrix_program(c, "%s_gets_%s" % (t, safe(e)), "void", "%s := %s;" % (LOCAL[t], e), assignable(t, et))
    c = "09_matrix_declare"
    for t in TYPES:
        for e, et in CORE + NEWS:
            matrix_program(c, "%s_init_%s" % (t, safe(e)), "void", "%s x := %s;" % (t, e), assignable(t, et))
    c = "10_matrix_argument"
    for t in TYPES:
        for e, et in CORE:
            matrix_program(c, "take%s_%s" % (t, safe(e)), "void", "take%s(%s);" % (t, e), assignable(t, et))
    c = "11_matrix_return"
    for t in TYPES:
        for e, et in CORE:
            matrix_program(c, "%s_returns_%s" % (t, safe(e)), t, "return %s;" % e, assignable(t, et))
    c = "12_matrix_field_assign"
    for t in TYPES:
        for e, et in CORE + NEWS[:5]:
            matrix_program(c, "f%s_gets_%s" % (t, safe(e)), "void", "h.f%s := %s;" % (t, e), assignable(t, et))
    c = "13_matrix_equality"
    for a, at in CORE:
        for b, bt in CORE:
            r = comparable(at, bt)
            if r is None:
                continue
            matrix_program(c, "%s_eq_%s" % (safe(a), safe(b)), "void", "int r := %s = %s;" % (a, b), r)
    c = "14_matrix_binop"
    ops = [("+", "plus"), ("-", "minus"), ("*", "times"), ("/", "div"), ("<", "lt"), (">", "gt"),
           ("and", "and"), ("or", "or")]
    bexprs = [("i", "int"), ("s", "string"), ("f", "Father"), ("ia", "IntArr"), ("nil", "nil"), ("v()", "void")]
    for op, opn in ops:
        pairs = [(a, b) for a in bexprs for b in bexprs] if op in ("+", "<") else \
            [(bexprs[x], bexprs[y]) for x, y in [(0, 0), (1, 1), (0, 1), (1, 0), (2, 2), (3, 3), (0, 4), (4, 0), (0, 5), (5, 0)]]
        for (a, at), (b, bt) in pairs:
            ok = (at == bt == "int") or (op == "+" and at == bt == "string")
            res = "string" if (at == bt == "string") else "int"
            matrix_program(c, "%s_%s_%s" % (safe(a), opn, safe(b)), "void",
                           "%s r := %s %s %s;" % (res, a, op, b), ok)
        # result type of a valid operation
        matrix_program(c, "result_%s_int_into_string" % opn, "void", "string r := i %s i;" % op, False)
        matrix_program(c, "result_%s_int_into_int" % opn, "void", "int r := i %s 2;" % op, True)
    matrix_program(c, "result_concat_into_int", "void", "int r := s + s;", False)
    matrix_program(c, "result_concat_into_string", "void", 'string r := s + "x" + rs();', True)
    matrix_program(c, "precedence_eq_of_concat", "void", 'int r := s + "b" = "ab";', True)
    matrix_program(c, "precedence_lt_then_eq", "void", "int r := 1 < 2 = 1;", True)
    matrix_program(c, "precedence_string_eq_chain", "void", 'int r := s = s = s;', False)
    matrix_program(c, "precedence_int_eq_chain", "void", "int r := i = i = i;", True)
    matrix_program(c, "precedence_concat_then_lt", "void", 'int r := s + s < s;', False)
    matrix_program(c, "precedence_mixed_logic", "void", "int r := 1 + 2 * 3 = 7 and 4 > 5 or i;", True)
    matrix_program(c, "parens_string_concat", "void", 'string r := (s + (s + s));', True)
    matrix_program(c, "parens_bad_mix", "void", 'string r := (s + (s + i));', False)


# =============================================================================
# 15. Division by a constant zero
# =============================================================================
def division():
    c = "15_division"

    def prog(name, line):
        T(c, name, """
            void main()
            {
                int x := 10;
                int y := 2;
                %s
            }
        """ % line)

    prog("divide_by_literal_zero", "x := x / 0; @E")
    prog("divide_by_parenthesized_zero", "x := x / (0); @E")
    prog("divide_by_minus_zero", "x := x / -0; @E")
    prog("divide_literal_by_zero", "x := 8 / 0; @E")
    prog("divide_zero_by_variable", "x := 0 / y;")
    prog("divide_by_variable", "x := x / y;")
    prog("divide_by_nonzero_literal", "x := x / 3 + x / -3;")
    prog("divide_by_expression", "x := x / (y - 2);")
    prog("divide_by_zero_inside_condition", "if (x / 0) { x := 1; } @E")
    prog("divide_by_zero_inside_call_arg", "PrintInt(x / 0); @E")
    prog("divide_by_zero_in_declaration", "int z := 1 / 0; @E")
    prog("divide_by_zero_nested", "x := (x + 1) * (y / 0); @E")
    prog("divide_string", 'x := "a" / 2; @E')
    T(c, "divide_by_zero_in_global_init", """
        int a := 5;
        int b := a / 0; @E
    """)
    T(c, "divide_by_zero_in_return", """
        int f(int a)
        {
            return a / 0; @E
        }
    """)


# =============================================================================
# 16. Functions, calls and return statements
# =============================================================================
def functions():
    c = "16_functions"
    T(c, "recursive_function", """
        int fib(int n)
        {
            if (n < 2) { return n; }
            return fib(n - 1) + fib(n - 2);
        }
    """)
    T(c, "call_function_defined_later", """
        void main()
        {
            int x := 1;
            x := later(); @E
        }
        int later() { return 1; }
    """)
    T(c, "mutual_recursion_not_allowed", """
        int isEven(int n)
        {
            if (n = 0) { return 1; }
            return isOdd(n - 1); @E
        }
        int isOdd(int n)
        {
            if (n = 0) { return 0; }
            return isEven(n - 1);
        }
    """)
    T(c, "call_undefined_function", """
        void main()
        {
            int x := 1;
            nope(); @E
        }
    """)
    T(c, "call_too_few_args", """
        int add(int a, int b) { return a + b; }
        void main()
        {
            int x := add(1); @E
        }
    """)
    T(c, "call_too_many_args", """
        int add(int a, int b) { return a + b; }
        void main()
        {
            int x := add(1, 2, 3); @E
        }
    """)
    T(c, "call_nullary_with_arg", """
        int one() { return 1; }
        void main()
        {
            int x := one(1); @E
        }
    """)
    T(c, "call_unary_without_arg", """
        int id(int a) { return a; }
        void main()
        {
            int x := id(); @E
        }
    """)
    T(c, "call_third_arg_wrong", """
        int f(int a, string b, int c) { return a; }
        void main()
        {
            int x := f(1, "b", "c"); @E
        }
    """)
    T(c, "call_args_swapped", """
        int f(int a, string b) { return a; }
        void main()
        {
            int x := f("b", 1); @E
        }
    """)
    T(c, "call_with_expression_args", """
        int f(int a, string b, int c) { return a; }
        void main()
        {
            string s := "q";
            int x := f(1 + 2 * 3, s + "b" + s, f(1, "a", 2));
        }
    """)
    T(c, "call_void_result_as_arg", """
        void nothing() { return; }
        void main()
        {
            int x := 1;
            PrintInt(nothing()); @E
        }
    """)
    T(c, "call_result_type_mismatch", """
        string name() { return "a"; }
        void main()
        {
            int x := name(); @E
        }
    """)
    T(c, "call_int_function_as_statement", """
        int f() { return 1; }
        void main() { f(); }
    """)
    T(c, "call_a_variable", """
        void main()
        {
            int x := 1;
            x(); @E
        }
    """)
    T(c, "call_a_global_variable", """
        int g := 3;
        void main()
        {
            int x := g(); @E
        }
    """)
    T(c, "call_an_array_typedef", """
        array IA = int[];
        void main()
        {
            int x := 1;
            IA(); @E
        }
    """)
    T(c, "call_function_shadowed_by_param", """
        int g() { return 1; }
        int f(int g) { return g(); } @E
    """)
    T(c, "call_function_shadowed_by_local", """
        int g() { return 1; }
        void main()
        {
            string g := "x"; int y := g(); @E
        }
    """)
    T(c, "function_used_as_value", """
        int f() { return 1; }
        void main()
        {
            int x := f; @E
        }
    """)
    T(c, "function_assigned_to", """
        int f() { return 1; }
        void main()
        {
            int x := 1;
            f := 2; @E
        }
    """)
    T(c, "printint_ok", """
        void main() { PrintInt(5); PrintInt(-5); PrintInt(1 + 2); }
    """)
    T(c, "printstring_ok", """
        void main() { PrintString("a"); PrintString(""); PrintString("a" + "b"); }
    """)
    T(c, "printint_string_arg", """
        void main()
        {
            PrintInt(1);
            PrintInt("a"); @E
        }
    """)
    T(c, "printstring_int_arg", """
        void main()
        {
            PrintString("a");
            PrintString(5); @E
        }
    """)
    T(c, "printint_no_args", """
        void main()
        {
            PrintInt(1);
            PrintInt(); @E
        }
    """)
    T(c, "printint_two_args", """
        void main()
        {
            PrintInt(1);
            PrintInt(1, 2); @E
        }
    """)
    T(c, "printint_nil_arg", """
        void main()
        {
            PrintInt(1);
            PrintInt(nil); @E
        }
    """)
    T(c, "printstring_nil_arg", """
        void main()
        {
            PrintString("a");
            PrintString(nil); @E
        }
    """)
    T(c, "printint_result_used", """
        void main()
        {
            int x := PrintInt(1); @E
        }
    """)
    T(c, "printint_object_arg", """
        class A { int x; }
        void main()
        {
            A a := new A;
            PrintInt(a.x);
            PrintInt(a); @E
        }
    """)
    T(c, "return_value_in_void_function", """
        void f()
        {
            int x := 1;
            return 1; @E
        }
    """)
    T(c, "return_nil_in_void_function", """
        void f()
        {
            int x := 1;
            return nil; @E
        }
    """)
    T(c, "return_void_call_in_void_function", """
        void g() { return; }
        void f()
        {
            int x := 1;
            return g(); @E
        }
    """)
    T(c, "empty_return_in_int_function", """
        int f()
        {
            int x := 1;
            return; @E
        }
    """)
    T(c, "empty_return_in_class_function", """
        class A { int x; }
        A f()
        {
            int x := 1;
            return; @E
        }
    """)
    T(c, "return_string_from_int_function", """
        int f()
        {
            int x := 1;
            return "a"; @E
        }
    """)
    T(c, "return_int_from_string_function", """
        string f()
        {
            int x := 1;
            return x; @E
        }
    """)
    T(c, "return_nil_from_int_function", """
        int f()
        {
            int x := 1;
            return nil; @E
        }
    """)
    T(c, "return_nil_from_string_function", """
        string f()
        {
            int x := 1;
            return nil; @E
        }
    """)
    T(c, "return_subclass", """
        class Father { int x; }
        class Son extends Father { int y; }
        Father f() { Son s := new Son; return s; }
        Father g() { return nil; }
    """)
    T(c, "return_superclass", """
        class Father { int x; }
        class Son extends Father { int y; }
        Son f()
        {
            Father fa := new Father;
            return fa; @E
        }
    """)
    T(c, "return_unrelated_class", """
        class A { int x; }
        class B { int x; }
        A f()
        {
            B b := new B;
            return b; @E
        }
    """)
    T(c, "missing_return_is_fine", """
        int f(int x)
        {
            if (x = 7)
            {
                return 1;
            }
        }
        string g() { PrintInt(1); }
    """)
    T(c, "return_checked_in_nested_blocks", """
        int f(int x)
        {
            while (x > 0)
            {
                if (x = 3)
                {
                    return "three"; @E
                }
                x := x - 1;
            }
            return 0;
        }
    """)
    T(c, "return_type_of_method_not_outer", """
        class A
        {
            string name() { return "a"; }
            int num() { return name(); } @E
        }
    """)
    T(c, "multiple_returns_all_checked", """
        int f(int x)
        {
            if (x) { return 1; }
            if (x - 1) { return 2; }
            return "x"; @E
        }
    """)
    T(c, "params_visible_in_body", """
        int f(int a, string b, int c)
        {
            PrintString(b);
            return a + c;
        }
    """)
    T(c, "duplicate_param_names", """
        int x;
        int f(int a, string a) { return 1; } @E
    """)
    T(c, "duplicate_param_names_same_type", """
        int x;
        int f(int a, int b, int a) { return 1; } @E
    """)
    T(c, "param_of_own_class_in_method", """
        class A
        {
            int x;
            int cmp(A other) { return x - other.x; }
        }
    """)
    T(c, "function_uses_global_defined_before", """
        int g := 3;
        int f() { return g + 1; }
    """)
    T(c, "function_uses_global_defined_after", """
        int f()
        {
            int x := 1;
            return g + x; @E
        }
        int g := 3;
    """)
    T(c, "function_assigns_global_defined_after", """
        void f()
        {
            int x := 1;
            g := x; @E
        }
        int g := 3;
    """)
    T(c, "function_uses_local_before_declaration", """
        void f()
        {
            int x := 1;
            y := x; @E
            int y := 2;
        }
    """)
    T(c, "local_init_uses_itself", """
        void f()
        {
            int x := 1;
            int y := y + 1; @E
        }
    """)
    T(c, "local_init_uses_previous_local", """
        void f()
        {
            int x := 1;
            int y := x + 1;
            string s := "a";
            string t := s + s;
        }
    """)
    T(c, "local_of_other_function_not_visible", """
        void f() { int secret := 1; }
        void g()
        {
            int x := 1;
            x := secret; @E
        }
    """)
    T(c, "param_of_other_function_not_visible", """
        void f(int secret) { PrintInt(secret); }
        void g()
        {
            int x := 1;
            x := secret; @E
        }
    """)
    T(c, "function_call_subclass_args", """
        class Father { int x; }
        class Son extends Father { int y; }
        class GrandSon extends Son { int z; }
        int f(Father a, Son b) { return a.x + b.y; }
        void main()
        {
            GrandSon g := new GrandSon;
            int r := f(g, g);
            r := f(nil, nil);
            Son s := new Son;
            r := f(s, g);
        }
    """)
    T(c, "function_call_superclass_arg", """
        class Father { int x; }
        class Son extends Father { int y; }
        int f(Son b) { return b.y; }
        void main()
        {
            Father fa := new Father;
            int r := f(fa); @E
        }
    """)


# =============================================================================
# 17. Conditions of if / while
# =============================================================================
def conditions():
    c = "17_conditions"
    PRE = """
        class A { int x; }
        array IA = int[];
        int ri() { return 1; }
        string rs() { return "s"; }
        void rv() { return; }
    """
    cases = [
        ("int_var", "i", True), ("int_literal", "1", True), ("negative_literal", "-1", True),
        ("comparison", "i < 3", True), ("equality", "s = s", True), ("logic", "i and 1 or 0", True),
        ("int_call", "ri()", True), ("int_field", "a.x", True), ("int_element", "arr[0]", True),
        ("string_var", "s", False), ("string_literal", '"s"', False), ("string_call", "rs()", False),
        ("concat", "s + s", False), ("object", "a", False), ("array", "arr", False), ("nil", "nil", False),
        ("void_call", "rv()", False),
    ]
    for kw in ("if", "while"):
        for name, cond, ok in cases:
            T(c, "%s_%s" % (kw, name), PRE + """
                void main()
                {
                    int i := 1;
                    string s := "a";
                    A a := new A;
                    IA arr := new int[2];
                    %s (%s) { i := 2; }%s
                }
            """ % (kw, cond, "" if ok else " @E"))
    T(c, "condition_error_reported_on_if_line", PRE + """
        void main()
        {
            string s := "a";
            if (s) @E
            {
                PrintInt(1);
            }
        }
    """)
    T(c, "condition_error_reported_on_while_line", PRE + """
        void main()
        {
            string s := "a";
            while (s) @E
            {
                PrintInt(1);
            }
        }
    """)
    T(c, "error_inside_else_branch", PRE + """
        void main()
        {
            int i := 1;
            if (i)
            {
                i := 2;
            }
            else
            {
                i := "x"; @E
            }
        }
    """)


# =============================================================================
# 18. Scope rules
# =============================================================================
def scopes():
    c = "18_scopes"
    T(c, "redeclare_after_if_block", """
        void f()
        {
            if (1) { int x := 1; }
            int x := 2;
        }
    """)
    T(c, "redeclare_after_while_block", """
        void f()
        {
            while (0) { int x := 1; }
            int x := 2;
        }
    """)
    T(c, "redeclare_after_else_block", """
        void f()
        {
            if (1) { int x := 1; } else { int y := 2; }
            int x := 3;
            int y := 4;
        }
    """)
    T(c, "if_block_var_not_visible_after", """
        void f()
        {
            if (1) { int x := 1; }
            PrintInt(x); @E
        }
    """)
    T(c, "while_block_var_not_visible_after", """
        void f()
        {
            while (1) { int x := 1; }
            PrintInt(x); @E
        }
    """)
    T(c, "else_block_var_not_visible_after", """
        void f()
        {
            if (1) { PrintInt(1); } else { int x := 1; }
            PrintInt(x); @E
        }
    """)
    T(c, "if_var_not_visible_in_else", """
        void f()
        {
            if (1) { int x := 1; } else { PrintInt(x); } @E
        }
    """)
    T(c, "same_name_in_if_and_else", """
        void f()
        {
            if (1) { int x := 1; } else { string x := "a"; PrintString(x); }
        }
    """)
    T(c, "same_name_in_sequential_ifs", """
        void f()
        {
            if (1) { int x := 1; }
            if (1) { string x := "a"; PrintString(x); }
            while (1) { int x := 3; }
            while (1) { string x := "b"; }
        }
    """)
    T(c, "class_after_function_with_if", """
        void f()
        {
            if (1) { int x := 1; }
        }
        class A { int y; }
    """)
    T(c, "array_after_function_with_if", """
        void f()
        {
            if (1) { PrintInt(1); }
        }
        array IA = int[];
    """)
    T(c, "class_after_function_with_if_else", """
        void f()
        {
            if (1) { PrintInt(1); } else { PrintInt(2); }
        }
        class A { int y; }
        array IA = int[];
    """)
    T(c, "class_after_function_with_nested_ifs", """
        void f(int a)
        {
            while (a)
            {
                if (a > 2) { if (a > 3) { PrintInt(a); } else { a := 0; } }
                a := a - 1;
            }
        }
        class A { int y; }
        A obj := new A;
        void g() { PrintInt(obj.y); }
    """)
    T(c, "class_after_method_with_if", """
        class A
        {
            int x;
            void f() { if (x) { x := 0; } }
        }
        class B extends A { int y; }
        array BA = B[];
    """)
    T(c, "global_var_after_function_with_if", """
        void f()
        {
            if (1) { int x := 1; }
        }
        int g := 5;
        int h() { return g; }
    """)
    T(c, "duplicate_global_after_function_with_if", """
        int g := 5;
        void f()
        {
            if (1) { int x := 1; }
        }
        int g := 6; @E
    """)
    T(c, "function_local_not_visible_after_function_with_if", """
        void f()
        {
            int local := 1;
            if (1) { int x := 1; }
        }
        int h() { return local; } @E
    """)
    T(c, "if_scope_local_not_visible_in_next_function", """
        void f()
        {
            if (1) { int leak := 1; }
        }
        int h() { return leak; } @E
    """)
    T(c, "while_scope_local_not_visible_in_next_function", """
        void f()
        {
            while (1) { int leak := 1; }
        }
        int h() { return leak; } @E
    """)
    T(c, "class_extends_after_function_with_if", """
        class A { int x; }
        void f() { if (1) { PrintInt(1); } }
        class B extends A { int y; }
        void g() { B b := new B; b.x := 1; b.y := 2; }
    """)
    T(c, "method_local_after_if_in_method", """
        class A
        {
            int x;
            void f()
            {
                if (x) { int t := 1; }
                string t := "a";
                PrintString(t);
            }
            void g() { x := 2; }
        }
    """)
    T(c, "field_resolution_after_if_in_method", """
        class A
        {
            int x;
            void f()
            {
                if (1) { string x := "inner"; PrintString(x); }
                x := 5;
            }
        }
    """)
    T(c, "field_resolution_after_if_in_method_wrong_type", """
        class A
        {
            int x;
            void f()
            {
                if (1) { string x := "inner"; }
                x := "outer"; @E
            }
        }
    """)
    T(c, "shadow_local_in_nested_block", """
        void f()
        {
            int x := 1;
            if (1)
            {
                string x := "a";
                x := x + "b";
            }
            x := x + 1;
        }
    """)
    T(c, "shadow_restored_after_block", """
        void f()
        {
            int x := 1;
            if (1)
            {
                string x := "a";
            }
            x := "b"; @E
        }
    """)
    T(c, "shadow_param_in_nested_block", """
        void f(int p)
        {
            if (p)
            {
                string p := "s";
                PrintString(p);
            }
            PrintInt(p);
        }
    """)
    T(c, "redeclare_param_in_body", """
        void f(int p)
        {
            string p := "s"; @E
        }
    """)
    T(c, "duplicate_local_same_block", """
        void f()
        {
            int x := 1;
            string x := "a"; @E
        }
    """)
    T(c, "duplicate_local_in_nested_block", """
        void f()
        {
            if (1)
            {
                int y := 1;
                int y := 2; @E
            }
        }
    """)
    T(c, "inner_block_sees_outer_local_param_global", """
        int g := 1;
        void f(int p)
        {
            int l := 2;
            while (p)
            {
                if (l)
                {
                    PrintInt(g + p + l);
                }
            }
        }
    """)
    T(c, "deep_nesting_shadowing", """
        void f()
        {
            int a := 1;
            if (1)
            {
                string a := "a";
                while (1)
                {
                    int a := 2;
                    if (1)
                    {
                        string a := "b";
                        while (1)
                        {
                            int a := 3;
                            a := a + 1;
                        }
                        a := a + "c";
                    }
                    a := a + 1;
                }
                a := a + "d";
            }
            a := a + 2;
        }
    """)
    T(c, "deep_nesting_wrong_type_at_level", """
        void f()
        {
            int a := 1;
            if (1)
            {
                string a := "a";
                while (1)
                {
                    int a := 2;
                }
                a := a + 1; @E
            }
        }
    """)
    T(c, "local_shadows_global_different_type", """
        string name := "g";
        void f()
        {
            int name := 3;
            name := name + 1;
        }
        void g() { name := name + "x"; }
    """)
    T(c, "local_shadows_global_global_type_used", """
        string name := "g";
        void f()
        {
            int name := 3;
            name := "x"; @E
        }
    """)
    T(c, "local_named_like_function_then_called", """
        int helper() { return 1; }
        void f()
        {
            int helper := 2; int y := helper(); @E
        }
    """)
    T(c, "local_named_like_class_then_used_as_type", """
        class A { int x; }
        void f()
        {
            int A := 2; A a := nil; @E
        }
    """)
    T(c, "field_resolves_before_global", """
        string x := "global";
        class A
        {
            int x;
            void f() { x := 5; }
        }
    """)
    T(c, "field_resolves_before_global_wrong_type", """
        int x := 1;
        class A
        {
            string x;
            void f() { x := 5; } @E
        }
    """)
    T(c, "inherited_field_resolves_before_global", """
        string x := "global";
        class Father { int x; }
        class Son extends Father
        {
            void f() { x := 5; }
        }
    """)
    T(c, "inherited_field_resolves_before_global_wrong_type", """
        int x := 1;
        class Father { string x; }
        class Son extends Father
        {
            void f() { x := 5; } @E
        }
    """)
    T(c, "local_resolves_before_field", """
        class A
        {
            int x;
            void f()
            {
                string x := "local";
                x := x + "y";
            }
        }
    """)
    T(c, "local_resolves_before_field_wrong_type", """
        class A
        {
            int x;
            void f()
            {
                string x := "local";
                x := 5; @E
            }
        }
    """)
    T(c, "param_resolves_before_field", """
        class A
        {
            int x;
            void f(string x) { x := "p"; }
            void g(string x) { x := 1; } @E
        }
    """)
    T(c, "global_used_in_method_when_no_member", """
        int counter := 0;
        class A
        {
            int x;
            void f() { counter := counter + x; }
        }
    """)
    T(c, "global_function_used_in_method", """
        int helper(int a) { return a; }
        class A
        {
            int x;
            int f() { return helper(x); }
        }
    """)
    T(c, "method_resolves_before_global_function", """
        int foo() { return 1; }
        class A
        {
            string foo() { return "a"; }
            void g() { string s := foo(); }
        }
    """)
    T(c, "method_resolves_before_global_function_wrong_type", """
        int foo() { return 1; }
        class A
        {
            string foo() { return "a"; }
            void g() { int s := foo(); } @E
        }
    """)
    T(c, "global_function_used_before_same_named_method", """
        int foo() { return 1; }
        class A
        {
            void g() { int s := foo(); }
            string foo() { return "a"; }
        }
    """)
    T(c, "inherited_method_resolves_before_global_function", """
        int foo() { return 1; }
        class Father { string foo() { return "a"; } }
        class Son extends Father
        {
            void g() { int s := foo(); } @E
        }
    """)
    T(c, "method_local_not_visible_in_other_method", """
        class A
        {
            void f() { int secret := 1; }
            void g() { PrintInt(secret); } @E
        }
    """)
    T(c, "method_param_not_visible_in_other_method", """
        class A
        {
            void f(int secret) { PrintInt(secret); }
            void g() { PrintInt(secret); } @E
        }
    """)
    T(c, "method_local_not_a_field", """
        class A
        {
            void f() { int secret := 1; }
        }
        void main()
        {
            A a := new A;
            PrintInt(a.secret); @E
        }
    """)
    T(c, "field_visible_in_later_methods", """
        class A
        {
            int x;
            void f() { x := 1; }
            int y;
            void g() { x := y; y := x; }
        }
    """)
    T(c, "class_scope_not_visible_globally", """
        class A
        {
            int member;
        }
        void main()
        {
            int x := 1;
            x := member; @E
        }
    """)
    T(c, "local_shadowing_field_in_block_restores", """
        class A
        {
            int x;
            void f()
            {
                if (1) { string x := "a"; }
                x := 5;
            }
        }
    """)
    T(c, "member_name_local_in_global_function", """
        class A { int x; }
        void f() { string x := "ok"; PrintString(x); }
    """)
    T(c, "while_inside_if_inside_else", """
        void f(int n)
        {
            if (n) { PrintInt(n); }
            else
            {
                if (n + 1)
                {
                    while (n < 10)
                    {
                        int k := n * 2;
                        n := n + k;
                    }
                    int k := 0;
                }
                string k := "z";
            }
            int k := 1;
        }
    """)


# =============================================================================
# 19. nil
# =============================================================================
def nil_tests():
    c = "19_nil"

    def prog(name, line):
        T(c, name, """
            class A { int x; }
            array IA = int[];
            int takeInt(int a) { return a; }
            void main()
            {
                A a := new A;
                IA arr := new int[2];
                int i := 1;
                string s := "s";
                %s
            }
        """ % line)

    prog("nil_to_class", "a := nil;")
    prog("nil_to_array", "arr := nil;")
    prog("nil_to_int", "i := nil; @E")
    prog("nil_to_string", "s := nil; @E")
    prog("nil_to_array_element_int", "arr[0] := nil; @E")
    prog("nil_eq_class", "i := a = nil; i := nil = a;")
    prog("nil_eq_array", "i := arr = nil; i := nil = arr;")
    prog("nil_eq_int", "i := i = nil; @E")
    prog("nil_eq_string", "i := nil = s; @E")
    prog("nil_eq_int_literal", "i := 0 = nil; @E")
    prog("nil_plus_int", "i := nil + 1; @E")
    prog("nil_concat_string", "s := s + nil; @E")
    prog("nil_less_than", "i := nil < a; @E")
    prog("nil_as_int_arg", "i := takeInt(nil); @E")
    prog("nil_as_condition", "if (nil) { i := 1; } @E")
    prog("nil_as_subscript", "i := arr[nil]; @E")
    prog("nil_as_array_size", "arr := new int[nil]; @E")
    T(c, "nil_return_for_class_and_array", """
        class A { int x; }
        array IA = int[];
        A f() { return nil; }
        IA g() { return nil; }
    """)
    T(c, "nil_field_init_class_field", """
        class A
        {
            A next := nil;
            int x := 0;
        }
    """)
    T(c, "nil_for_class_param_through_method", """
        class A
        {
            int x;
            int f(A other) { return 1; }
        }
        void main()
        {
            A a := new A;
            int r := a.f(nil);
        }
    """)


# =============================================================================
# 20. Whole programs (valid) and the same programs with one injected error
# =============================================================================
LINKED_LIST = """
class Node
{
    int value;
    Node next;
    int sum()
    {
        if (next = nil)
        {
            return value;
        }
        return value + next.sum();
    }
}
class List
{
    Node head;
    int size;
    void push(int v)
    {
        Node n := new Node;
        n.value := v; //1
        n.next := head;
        head := n;
        size := size + 1;
    }
    int total()
    {
        if (head = nil)
        {
            return 0;
        }
        return head.sum(); //2
    }
}
void main()
{
    List l := new List;
    int i := 0;
    while (i < 10)
    {
        l.push(i * i); //3
        i := i + 1;
    }
    PrintInt(l.total()); //4
    PrintInt(l.size);
}
"""

SHAPES = """
class Shape
{
    string name;
    int area() { return 0; }
    string describe() { return name; }
}
class Rect extends Shape
{
    int w;
    int h;
    int area() { return w * h; }
}
class Square extends Rect
{
    void setSide(int s) { w := s; h := s; }
}
class Circle extends Shape
{
    int r;
    int area() { return 3 * r * r; } //1
}
array Shapes = Shape[];
int totalArea(Shapes arr, int n)
{
    int i := 0;
    int sum := 0;
    while (i < n)
    {
        if (arr[i] = nil)
        {
            PrintString("empty");
        }
        else
        {
            sum := sum + arr[i].area(); //2
        }
        i := i + 1;
    }
    return sum;
}
void main()
{
    Shapes arr := new Shape[3]; //3
    Square sq := new Square;
    sq.setSide(4); //4
    sq.name := "square";
    Circle c := new Circle;
    c.r := 2;
    arr[0] := sq;
    arr[1] := c;
    arr[2] := nil;
    PrintInt(totalArea(arr, 3)); //5
    PrintString(arr[0].describe());
    Rect r := sq; //6
    Shape s := r;
    if (s = sq) //7
    {
        PrintString("same");
    }
}
"""

MATRIX = """
array Row = int[];
array Matrix = Row[];
Matrix makeMatrix(int n, int m)
{
    Matrix mat := new Row[n]; //1
    int i := 0;
    while (i < n)
    {
        mat[i] := new int[m]; //2
        int j := 0;
        while (j < m)
        {
            mat[i][j] := i * m + j; //3
            j := j + 1;
        }
        i := i + 1;
    }
    return mat;
}
int trace(Matrix mat, int n)
{
    int t := 0;
    int k := 0;
    while (k < n)
    {
        t := t + mat[k][k]; //4
        k := k + 1;
    }
    return t;
}
void main()
{
    Matrix a := makeMatrix(3, 3);
    PrintInt(trace(a, 3)); //5
    Row r := a[0]; //6
    r[1] := 42; //7
    a[2] := r;
}
"""

COUNTER = """
int counter := 0;
string label := "global";
class Counter
{
    int counter;
    string label := "member";
    void inc()
    {
        counter := counter + 1;
        label := label + "x"; //1
    }
    void reset()
    {
        string counter := "shadow";
        PrintString(counter); //2
    }
}
void bump()
{
    counter := counter + 1;
    if (counter > 10)
    {
        string counter := "big";
        PrintString(counter);
        while (1)
        {
            int counter := 5;
            PrintInt(counter);
        }
    }
    PrintInt(counter); //3
}
"""

STRINGS = """
string repeat(string s, int n)
{
    string result := "";
    int i := 0;
    while (i < n)
    {
        result := result + s; //1
        i := i + 1;
    }
    return result; //2
}
int isEmpty(string s) { return s = ""; }
void main()
{
    string greeting := repeat("ab", 3);
    if (isEmpty(greeting) = 0) { PrintString(greeting); } //3
    int ok := greeting = "ababab" and 1; //4
}
"""

BANK = """
class Account
{
    int balance;
    string owner;
    int deposit(int amount)
    {
        if (amount < 0) { return 0; }
        balance := balance + amount;
        return 1;
    }
    int withdraw(int amount)
    {
        if (amount > balance) { return 0; }
        balance := balance - amount; //1
        return 1;
    }
}
class Savings extends Account
{
    int rate;
    int withdraw(int amount) { return 0; } //2
    void addInterest() { balance := balance + balance * rate / 100; } //3
}
array Accounts = Account[];
class Bank
{
    Accounts accounts;
    int count;
    void init(int capacity) { accounts := new Account[capacity]; count := 0; } //4
    void add(Account a) { accounts[count] := a; count := count + 1; } //5
    int total()
    {
        int i := 0;
        int sum := 0;
        while (i < count) { sum := sum + accounts[i].balance; i := i + 1; } //6
        return sum;
    }
}
void main()
{
    Bank b := new Bank;
    b.init(10);
    Savings s := new Savings;
    s.owner := "dana"; //7
    s.rate := 5;
    int ok := s.deposit(100);
    b.add(s); //8
    Account plain := new Account;
    b.add(plain);
    PrintInt(b.total());
}
"""


def programs():
    c = "20_programs"
    progs = {
        "linked_list": (LINKED_LIST, {
            1: 'n.value := "v";',
            2: "return head.sum;",
            3: 'l.push("a");',
            4: "PrintInt(l.head);",
        }),
        "shapes": (SHAPES, {
            1: "int area(int k) { return 3 * r * r; }",
            2: "sum := sum + arr[i].w;",
            3: "Shapes arr := new Square[3];",
            4: "c.setSide(4);",
            5: "PrintInt(totalArea(arr));",
            6: "Square r := new Rect;",
            7: "if (c = sq)",
        }),
        "matrix": (MATRIX, {
            1: "Matrix mat := new int[n];",
            2: "mat[i] := new Row[m];",
            3: 'mat[i][j] := "x";',
            4: "t := t + mat[k];",
            5: "PrintInt(trace(a[0], 3));",
            6: "Row r := a;",
            7: "r[-1] := 42;",
        }),
        "counter": (COUNTER, {
            1: "label := 5;",
            2: "PrintInt(counter);",
            3: "PrintString(counter);",
        }),
        "strings": (STRINGS, {
            1: "result := result + i;",
            2: "return n;",
            3: "if (isEmpty(greeting) = greeting) { PrintString(greeting); }",
            4: 'int ok := greeting < "b";',
        }),
        "bank": (BANK, {
            1: "balance := balance - owner;",
            2: "string withdraw(int amount) { return \"no\"; }",
            3: "void addInterest() { balance := balance + balance * rate / 0; }",
            4: "void init(int capacity) { accounts := new Savings[capacity]; count := 0; }",
            5: "void add(Account a) { accounts[count] := count; count := count + 1; }",
            6: "while (i < count) { sum := sum + accounts[i].rate; i := i + 1; }",
            7: "s.owner := 7;",
            8: "b.add(b);",
        }),
    }
    for pname, (src, muts) in progs.items():
        clean = re.sub(r"[ \t]*//\d+", "", src)
        T(c, "%s_valid" % pname, clean)
        for k, repl in muts.items():
            out = []
            for line in src.strip("\n").split("\n"):
                m = re.search(r"//(\d+)\s*$", line)
                if m and int(m.group(1)) == k:
                    indent = re.match(r"\s*", line).group(0)
                    line = indent + repl + " @E"
                else:
                    line = re.sub(r"[ \t]*//\d+", "", line)
                out.append(line)
            T(c, "%s_error_%d" % (pname, k), "\n".join(out))
        T(c, "%s_valid_crlf" % pname, clean, crlf=True)


# =============================================================================
# 21. Line numbers and "first error wins"
# =============================================================================
def line_numbers():
    c = "21_line_numbers"
    T(c, "first_of_two_errors_reported", """
        void main()
        {
            int x := "a"; @E
            string y := 5;
        }
    """)
    T(c, "first_of_two_errors_across_functions", """
        void f() { int x := 1; x := nope; } @E
        void g() { int y := "s"; }
    """)
    T(c, "class_error_before_function_error", """
        class A
        {
            int x;
            int x; @E
        }
        void g() { int y := "s"; }
    """)
    T(c, "error_after_blank_lines_and_comments", """
        // leading comment

        /* block
           comment
           over several lines */


        int x := 1;
        // another

        string s := x; @E
    """)
    T(c, "error_after_comment_with_all_allowed_chars", """
        /* ( ) [ ] { } ? ! + - * / . ;
           letters ABC xyz and digits 0123456789 */
        int x := 1;
        int y := "q"; @E
    """)
    T(c, "error_on_line_one", """
        int x := "one"; @E
        int y := 2;
    """)
    T(c, "error_on_last_line", """
        int x := 1;
        int y := 2;
        int z := 3;
        string w := 4; @E
    """)
    T(c, "error_in_crlf_file", """
        int x := 1;
        /* comment
           here */
        void f()
        {
            x := "s"; @E
        }
    """, crlf=True)
    T(c, "error_with_tabs", "int x := 1;\n\t\tvoid f()\n\t{\n\t\tx\t:=\t\"s\"; @E\n\t}\n")
    long_body = "\n".join("    x := x + %d;" % i for i in range(1, 120))
    T(c, "error_at_line_after_long_body", "void f()\n{\n    int x := 0;\n" + long_body +
      "\n    x := \"late\"; @E\n}\n")
    T(c, "error_in_method_of_second_class", """
        class A
        {
            int a;
            int f() { return a; }
        }
        class B extends A
        {
            int b;
            int g() { return a + b; }
            int h() { return c; } @E
        }
    """)
    T(c, "error_in_class_header_line", """
        class A { int a; }
        class B extends C @E
        {
            int b;
        }
    """)
    T(c, "error_in_function_header_line", """
        int x;
        int f(int a, Nope b) @E
        {
            return a;
        }
    """)
    T(c, "error_in_return_type_header_line", """
        int x;
        Nope f(int a) @E
        {
            return nil;
        }
    """)
    T(c, "override_error_on_method_header_line", """
        class A { int f(int a) { return a; } }
        class B extends A
        {
            int b;
            string f(int a) @E
            {
                return "s";
            }
        }
    """)
    T(c, "while_condition_error_line_not_body", """
        void f()
        {
            int x := 1;
            while ("s") @E
            {
                x := x + 1;
                x := "bad";
            }
        }
    """)


# =============================================================================
# 22. Declaration order across classes / globals, and more resolution cases
# =============================================================================
def order():
    c = "22_order_and_resolution"
    T(c, "method_uses_global_declared_before_class", """
        int g := 5;
        class A { int f() { return g; } }
    """)
    T(c, "method_uses_global_declared_after_class", """
        class A
        {
            int x;
            int f() { return g; } @E
        }
        int g := 5;
    """)
    T(c, "method_calls_function_defined_after_class", """
        class A
        {
            int x;
            int f() { return later(); } @E
        }
        int later() { return 1; }
    """)
    T(c, "method_calls_function_defined_before_class", """
        int before() { return 1; }
        class A { int f() { return before(); } }
    """)
    T(c, "field_of_array_type_defined_after_class", """
        class A
        {
            int x;
            IA data; @E
        }
        array IA = int[];
    """)
    T(c, "global_between_classes_used_in_later_class", """
        class A { int x; }
        A shared := new A;
        class B { int f() { return shared.x; } }
    """)
    T(c, "field_named_like_global_function_called_in_method", """
        int helper() { return 1; }
        class A
        {
            int helper;
            int f() { return helper(); } @E
        }
    """)
    T(c, "method_name_used_as_value", """
        class A
        {
            int m() { return 1; }
            int f() { int x := m; return x; } @E
        }
    """)
    T(c, "local_named_like_method_then_called", """
        class A
        {
            int m() { return 1; }
            int f() { int m := 2; return m(); } @E
        }
    """)
    T(c, "local_named_like_method_used_as_value", """
        class A
        {
            int m() { return 1; }
            int f() { int m := 2; return m; }
        }
    """)
    T(c, "array_elements_as_call_args", """
        class Father { int i; }
        array IA = int[];
        array SA = string[];
        array FA = Father[];
        int take(Father f, int i, string s) { return i; }
        void main()
        {
            IA ia := new int[2];
            SA sa := new string[2];
            FA fa := new Father[2];
            PrintInt(ia[0]);
            PrintString(sa[1]);
            int r := take(fa[0], ia[1], sa[0]);
            r := take(fa[0], sa[0], sa[0]); @E
        }
    """)
    T(c, "class_after_function_with_while", """
        void f() { while (1) { int x := 1; } }
        class A { int y; }
    """)
    T(c, "class_after_method_with_while_and_else", """
        class A
        {
            int x;
            void f() { while (x) { if (x) { x := 1; } else { x := 0; } } }
        }
        class B extends A { int y; void g() { x := y; } }
        array BA = B[];
    """)
    T(c, "inherited_field_after_nested_blocks_in_subclass_method", """
        class Father { int x; string s; }
        class Son extends Father
        {
            int f(int n)
            {
                while (n > 0)
                {
                    if (n > 5) { string x := "big"; s := s + x; }
                    else { int s := 3; x := x + s; }
                    n := n - 1;
                }
                x := x + 1;
                s := s + "done";
                return x;
            }
        }
    """)
    T(c, "inherited_field_type_after_nested_blocks", """
        class Father { int x; }
        class Son extends Father
        {
            void f()
            {
                if (1) { string x := "shadow"; }
                x := "back"; @E
            }
        }
    """)


def main():
    spec_tables()
    lexical()
    syntax()
    declarations()
    classes()
    overriding()
    arrays()
    matrices()
    division()
    functions()
    conditions()
    scopes()
    nil_tests()
    programs()
    line_numbers()
    order()

    for d in (CASES, EXPECTED):
        if d.exists():
            shutil.rmtree(d)
    seen = set()
    for cat, name, src, exp in TESTS:
        key = (cat, name)
        assert key not in seen, "duplicate test name %s/%s" % key
        seen.add(key)
        (CASES / cat).mkdir(parents=True, exist_ok=True)
        (EXPECTED / cat).mkdir(parents=True, exist_ok=True)
        with open(CASES / cat / (name + ".txt"), "w", newline="") as fh:
            fh.write(src)
        with open(EXPECTED / cat / (name + ".txt"), "w", newline="") as fh:
            fh.write(exp)
    ok = sum(1 for t in TESTS if t[3] == "OK")
    print("generated %d tests (%d OK, %d ERROR) in %d categories"
          % (len(TESTS), ok, len(TESTS) - ok, len({t[0] for t in TESTS})))


if __name__ == "__main__":
    main()
