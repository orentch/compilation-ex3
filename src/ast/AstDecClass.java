package ast;

import types.*;
import symboltable.*;

public class AstDecClass extends AstDec
{
	/********/
	/* NAME */
	/********/
	public String name;

	/****************/
	/* DATA MEMBERS */
	/****************/
	public AstTypeNameList dataMembers;
	public String parentName;
	public AstDecList body;

	/******************/
	/* CONSTRUCTOR(S) */
	/******************/
	public AstDecClass(String name, AstTypeNameList dataMembers)
	{
		/******************************/
		/* SET A UNIQUE SERIAL NUMBER */
		/******************************/
		serialNumber = AstNodeSerialNumber.getFresh();
	
		this.name = name;
		this.dataMembers = dataMembers;
	}

	public AstDecClass(String name, String parentName, AstDecList body)
	{
		serialNumber = AstNodeSerialNumber.getFresh();
		this.name = name;
		this.parentName = parentName;
		this.body = body;
	}
		
	/*********************************************************/
	/* The printing message for a class declaration AST node */
	/*********************************************************/
	public void printMe()
	{
		/*************************************/
		/* RECURSIVELY PRINT HEAD + TAIL ... */
		/*************************************/
		System.out.format("CLASS DEC = %s\n",name);
		if (dataMembers != null) dataMembers.printMe();
		
		/***************************************/
		/* PRINT Node to AST GRAPHVIZ DOT file */
		/***************************************/
		AstGraphviz.getInstance().logNode(
                serialNumber,
			String.format("CLASS\n%s",name));
		
		/****************************************/
		/* PRINT Edges to AST GRAPHVIZ DOT file */
		/****************************************/
		if (dataMembers != null)
		{
			AstGraphviz.getInstance().logEdge(serialNumber, dataMembers.serialNumber);
		}
	}

	@Override
	public Type semantMe()
	{
		SymbolTable st = SymbolTable.getInstance();

		/* [1] Class declarations are only allowed in the global scope */
		if (!st.inGlobalScope())
		{
			throwError();
		}

		/* [2] Class name must not already exist in the global scope */
		if (st.findInCurrentScope(name) != null)
		{
			throwError();
		}

		/* [3] Resolve parent class if EXTENDS is present */
		TypeClass parentClass = null;
		if (parentName != null)
		{
			Type parentType = st.findType(parentName);
			if (parentType == null || !(parentType instanceof TypeClass))
			{
				throwError();
			}
			parentClass = (TypeClass) parentType;
		}

		/* [4] Register TypeClass BEFORE analyzing body so self-references work */
		TypeClass classType = new TypeClass(parentClass, name, null);
		st.enterType(name, classType);

		/* [5] Open class scope, analyze fields & methods, then restore context */
		TypeClass prevClass = st.currentClass;
		st.currentClass = classType;
		st.beginScope();

		if (body != null)
		{
			body.semantMe();
		}

		st.endScope();
		st.currentClass = prevClass;

		return null;
	}
}
