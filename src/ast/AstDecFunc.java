package ast;

import types.*;
import symboltable.*;

public class AstDecFunc extends AstDec
{
	/****************/
	/* DATA MEMBERS */
	/****************/
	public String returnTypeName;
	public String name;
	public AstTypeNameList params;
	public AstStmtList body;
	
	/******************/
	/* CONSTRUCTOR(S) */
	/******************/
	public AstDecFunc(
		String returnTypeName,
		String name,
		AstTypeNameList params,
		AstStmtList body)
	{
		/******************************/
		/* SET A UNIQUE SERIAL NUMBER */
		/******************************/
		serialNumber = AstNodeSerialNumber.getFresh();

		this.returnTypeName = returnTypeName;
		this.name = name;
		this.params = params;
		this.body = body;
	}

	/************************************************************/
	/* The printing message for a function declaration AST node */
	/************************************************************/
	public void printMe()
	{
		/*************************************************/
		/* AST NODE TYPE = AST NODE FUNCTION DECLARATION */
		/*************************************************/
		System.out.format("FUNC(%s):%s\n",name,returnTypeName);

		/***************************************/
		/* RECURSIVELY PRINT params + body ... */
		/***************************************/
		if (params != null) params.printMe();
		if (body   != null) body.printMe();
		
		/***************************************/
		/* PRINT Node to AST GRAPHVIZ DOT file */
		/***************************************/
		AstGraphviz.getInstance().logNode(
                serialNumber,
			String.format("FUNC(%s)\n:%s\n",name,returnTypeName));
		
		/****************************************/
		/* PRINT Edges to AST GRAPHVIZ DOT file */
		/****************************************/
		if (params != null) AstGraphviz.getInstance().logEdge(serialNumber,params.serialNumber);
		if (body   != null) AstGraphviz.getInstance().logEdge(serialNumber,body.serialNumber);
	}

	@Override
	public Type semantMe()
	{
		SymbolTable st = SymbolTable.getInstance();

		/* [1] Reject duplicate function/member name in the current scope */
		if (st.findInCurrentScope(name) != null)
		{
			throwError();
		}

		/* [2] Resolve return type (void or any valid type) */
		Type returnType = st.findType(returnTypeName);
		if (returnType == null)
		{
			throwError();
		}

		/* [3] Build parameter TypeList in left-to-right source order */
		TypeList paramHead = null;
		TypeList paramTail = null;
		for (AstTypeNameList it = params; it != null; it = it.tail)
		{
			Type paramType = st.findType(it.head.type);
			if (!Type.isValidVarType(paramType))
			{
				it.head.throwError();
			}
			TypeList node = new TypeList(paramType, null);
			if (paramHead == null)
			{
				paramHead = node;
				paramTail = node;
			}
			else
			{
				paramTail.tail = node;
				paramTail = node;
			}
		}

		/* [4] If inside a class, validate inheritance/override rules */
		if (st.currentClass != null && st.currentClass.father != null)
		{
			Type inherited = st.currentClass.father.findMember(name);
			if (inherited != null)
			{
				/* Cannot override an inherited field with a method */
				if (!(inherited instanceof TypeFunction))
				{
					throwError();
				}
				/* Overriding method must match return type & parameter types identically */
				TypeFunction parentMethod = (TypeFunction) inherited;
				if (returnType != parentMethod.returnType || !sameParamTypes(paramHead, parentMethod.params))
				{
					throwError();
				}
			}
		}

		/* [5] Register function BEFORE analyzing body so recursion works */
		TypeFunction funcType = new TypeFunction(returnType, name, paramHead);
		st.enter(name, funcType);
		if (st.currentClass != null)
		{
			st.currentClass.addMember(funcType);
		}

		/* [6] Open function scope, enter parameters, analyze body */
		Type prevReturnType = st.currentReturnType;
		st.currentReturnType = returnType;
		st.beginScope();

		for (AstTypeNameList it = params; it != null; it = it.tail)
		{
			if (st.findInCurrentScope(it.head.name) != null)
			{
				it.head.throwError();
			}
			Type paramType = st.findType(it.head.type);
			st.enter(it.head.name, paramType);
		}

		if (body != null)
		{
			body.semantMe();
		}

		st.endScope();
		st.currentReturnType = prevReturnType;

		return null;
	}

	private boolean sameParamTypes(TypeList a, TypeList b)
	{
		while (a != null && b != null)
		{
			if (a.head != b.head)
			{
				return false;
			}
			a = a.tail;
			b = b.tail;
		}
		return a == null && b == null;
	}
}
