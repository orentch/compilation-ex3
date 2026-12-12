package ast;

import types.*;
import symboltable.*;

public class AstDecVar extends AstDec
{
	/****************/
	/* DATA MEMBERS */
	/****************/
	public String type;
	public String name;
	public AstExp initialValue;
	
	/******************/
	/* CONSTRUCTOR(S) */
	/******************/
	public AstDecVar(String type, String name, AstExp initialValue)
	{
		/******************************/
		/* SET A UNIQUE SERIAL NUMBER */
		/******************************/
		serialNumber = AstNodeSerialNumber.getFresh();

		this.type = type;
		this.name = name;
		this.initialValue = initialValue;
	}

	/************************************************************/
	/* The printing message for a variable declaration AST node */
	/************************************************************/
	public void printMe()
	{
		/****************************************/
		/* AST NODE TYPE = AST VAR DECLARATION */
		/***************************************/
		if (initialValue != null) System.out.format("VAR-DEC(%s):%s := initialValue\n",name,type);
		if (initialValue == null) System.out.format("VAR-DEC(%s):%s                \n",name,type);

		/**************************************/
		/* RECURSIVELY PRINT initialValue ... */
		/**************************************/
		if (initialValue != null) initialValue.printMe();

		/**********************************/
		/* PRINT to AST GRAPHVIZ DOT file */
		/**********************************/
		AstGraphviz.getInstance().logNode(
                serialNumber,
			String.format("VAR\nDEC(%s)\n:%s",name,type));

		/****************************************/
		/* PRINT Edges to AST GRAPHVIZ DOT file */
		/****************************************/
		if (initialValue != null) AstGraphviz.getInstance().logEdge(serialNumber,initialValue.serialNumber);
			
	}

	@Override
	public Type semantMe()
	{
		SymbolTable st = SymbolTable.getInstance();

		if (st.findInCurrentScope(name) != null)
		{
			throwError();
		}

		Type elemType = st.findType(type);
		if (!Type.isValidVarType(elemType))
		{
			throwError();
		}

		boolean inClassBody = st.currentClass != null && st.currentReturnType == null;

		if (inClassBody)
		{
			if (st.currentClass.father != null && st.currentClass.father.findMember(name) != null)
			{
				throwError();
			}

			if (initialValue != null &&
				!(initialValue instanceof AstExpInt ||
				  initialValue instanceof AstExpString ||
				  initialValue instanceof AstExpNil))
			{
				throwError();
			}
		}

		if (initialValue != null)
		{
			Type initType = initialValue.semantMe();
			if (!Type.canAssign(elemType, initType))
			{
				throwError();
			}
		}

		st.enter(name, elemType);
		if (inClassBody)
		{
			st.currentClass.addMember(new TypeClassVarDec(elemType, name));
		}

		return null;
	}
}
