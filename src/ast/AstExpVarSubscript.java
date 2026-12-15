package ast;

import types.*;

public class AstExpVarSubscript extends AstExpVar
{
	public AstExpVar var;
	public AstExp subscript;
	
	/******************/
	/* CONSTRUCTOR(S) */
	/******************/
	public AstExpVarSubscript(AstExpVar var, AstExp subscript)
	{
		System.out.print("====================== var -> var [ exp ]\n");
		this.var = var;
		this.subscript = subscript;
	}

	/*****************************************************/
	/* The printing message for a subscript var AST node */
	/*****************************************************/
	public void printMe()
	{
		/*************************************/
		/* AST NODE TYPE = AST SUBSCRIPT VAR */
		/*************************************/
		System.out.print("AST NODE SUBSCRIPT VAR\n");

		/****************************************/
		/* RECURSIVELY PRINT VAR + SUBSRIPT ... */
		/****************************************/
		if (var != null) var.printMe();
		if (subscript != null) subscript.printMe();
	}

	@Override
	public Type semantMe()
	{
		Type varType = var.semantMe();
		if (varType == null || !varType.isArray())
		{
			throwError();
		}

		Type idxType = subscript.semantMe();
		if (idxType != TypeInt.getInstance())
		{
			throwError();
		}

		/* a constant subscript must be greater than or equal to 0 */
		Integer constIdx = subscript.constValue();
		if (constIdx != null && constIdx < 0)
		{
			throwError();
		}

		return ((TypeArray) varType).elementType;
	}
}
